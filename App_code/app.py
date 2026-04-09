from flask import Flask, render_template, request, jsonify, send_from_directory
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import plotly.express as px
import plotly.graph_objects as go
from sklearn.metrics import silhouette_score
import json
import traceback
import PyPDF2
from docx import Document
import os
import time

app = Flask(__name__)

# Disable template caching for development
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0



# Load and preprocess data at startup
print("Loading data...")
df_raw = pd.read_csv('data/milkman.csv')
numeric_columns = ['my', 'fatpct', 'protpct', 'lactpct', 'scc']
for col in numeric_columns:
    df_raw[col] = pd.to_numeric(df_raw[col], errors='coerce')

# Handle missing values
df_raw[numeric_columns] = df_raw[numeric_columns].fillna(df_raw[numeric_columns].mean())
# Only drop rows if non-numeric columns have NaN (like 'race')
df_raw = df_raw.dropna(subset=['race'])
print(f"Data loaded: {len(df_raw)} rows")

# Global variables for caching
cached_df = df_raw.copy()
cached_scaler = StandardScaler()

def load_data():
    global cached_df
    return cached_df

@app.route('/')
def index():
    # Add cache-busting timestamp for development
    cache_buster = int(time.time()) if app.debug else '1'
    return render_template('index.html', cache_version=cache_buster)

@app.route('/get_features')
def get_features():
    features = {
        'my': 'Mælkeydelse (kg/malkning)',
        'fatpct': 'Fedtprocent i mælken (%)',
        'protpct': 'Proteinprocent i mælken (%)',
        'lactpct': 'Laktoseprocent i mælken (%)',
        'scc': 'Somatisk celletal (1000 celler/mL)'
    }
    return jsonify(features=features)

@app.route('/cluster', methods=['POST'])
def cluster():
    try:
        # Get and validate input data
        data = request.json
        if not data:
            return jsonify({
                'success': False,
                'error': 'Ingen data modtaget'
            })

        # Get and validate k
        try:
            k = int(data.get('k', 2))
            if k < 2 or k > 6:
                return jsonify({
                    'success': False,
                    'error': 'K skal være mellem 2 og 6'
                })
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'Ugyldigt antal klynger'
            })

        # Get and validate features
        selected_features = data.get('features', [])
        if len(selected_features) < 2:
            return jsonify({
                'success': False,
                'error': 'Vælg venligst mindst 2 features'
            })
        
        # Validate feature selection
        if not selected_features or len(selected_features) < 2:
            return jsonify({
                'success': False,
                'error': 'Vælg venligst mindst 2 features'
            })
        
        df = load_data()
        
        # Validate features exist in dataset
        invalid_features = [f for f in selected_features if f not in df.columns]
        if invalid_features:
            return jsonify({
                'success': False,
                'error': f'Ugyldige features: {", ".join(invalid_features)}'
            })
        
        # Prepare the data
        X = df[selected_features].copy()
        
        # Convert to numeric and handle missing values
        for col in selected_features:
            X[col] = pd.to_numeric(X[col], errors='coerce')
        X = X.fillna(X.mean())
        
        # Check for constant columns
        constant_cols = [col for col in X.columns if X[col].nunique() == 1]
        if constant_cols:
            return jsonify({
                'success': False,
                'error': f'Features med konstante værdier: {", ".join(constant_cols)}'
            })
        
        # Scale the data
        X = X.astype(np.float64)
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # For large datasets, use sample for clustering then predict full dataset
        if len(X_scaled) > 50000:
            # Sample for initial clustering (much faster)
            sample_size = min(10000, len(X_scaled))
            sample_indices = np.random.choice(len(X_scaled), sample_size, replace=False)
            X_sample = X_scaled[sample_indices]
            
            # Perform clustering on sample
            kmeans = KMeans(
                n_clusters=k,
                n_init=10,  # Reduced for speed
                max_iter=50,  # Reduced for speed
                random_state=42,
                algorithm='lloyd'  # Lloyd algorithm for large datasets
            )
            kmeans.fit(X_sample)
            
            # Predict on full dataset using fitted centroids
            clusters = kmeans.predict(X_scaled)
        else:
            # Original method for smaller datasets
            kmeans = KMeans(
                n_clusters=k,
                n_init='auto',
                max_iter=100,
                random_state=42,
                algorithm='elkan'
            )
            clusters = kmeans.fit_predict(X_scaled)
        
        # Calculate silhouette score on sample for speed (still representative)
        if len(X_scaled) > 50000:
            # Use same sample as clustering for consistency
            sil_sample_size = min(5000, len(X_scaled))
            sil_indices = np.random.choice(len(X_scaled), sil_sample_size, replace=False)
            sil_score = silhouette_score(X_scaled[sil_indices], clusters[sil_indices]) if len(np.unique(clusters)) > 1 else 0
        else:
            sil_score = silhouette_score(X_scaled, clusters) if len(np.unique(clusters)) > 1 else 0
        
        # Prepare visualization data - sample for performance
        if len(X_scaled) > 10000:
            # Sample points for visualization to improve browser performance
            viz_sample_size = min(8000, len(X_scaled))
            viz_indices = np.random.choice(len(X_scaled), viz_sample_size, replace=False)
            plot_data = pd.DataFrame(X_scaled[viz_indices], columns=selected_features)
            plot_data['Cluster'] = clusters[viz_indices]
        else:
            plot_data = pd.DataFrame(X_scaled, columns=selected_features)
            plot_data['Cluster'] = clusters
        
        # Calculate cluster statistics including breed distribution
        cluster_stats = {}
        # Need to ensure df aligns with X after preprocessing
        df_aligned = df.loc[X.index]  # Use the same indices as X
        for cluster_id in range(int(k)):  # Ensure we're using int for range
            mask = clusters == cluster_id
            cluster_data = X[mask]
            cluster_breeds = df_aligned.loc[mask, 'race'].value_counts()
            total_in_cluster = int(len(cluster_data))  # Ensure integer count
            
            breed_dist = {}
            # Note: Holstein is stored with quotes in the CSV, so we need to handle both formats
            breed_mappings = {'RDM': 'RDM', 'Jersey': 'Jersey', 'Holstein': 'Holstein', '"Holstein"': 'Holstein'}
            for breed_key in ['RDM', 'Jersey', 'Holstein']:
                # Check both quoted and unquoted versions
                count = 0
                for csv_breed, mapped_breed in breed_mappings.items():
                    if mapped_breed == breed_key:
                        count += cluster_breeds.get(csv_breed, 0)
                pct = round((count / total_in_cluster * 100), 1) if total_in_cluster > 0 else 0
                breed_dist[breed_key] = {'count': int(count), 'percent': pct}
            
            # Calculate mean values for each selected feature in this cluster
            feature_means = {}
            for feat in selected_features:
                mean_val = cluster_data[feat].mean()
                feature_means[feat] = round(float(mean_val), 2)
            
            cluster_stats[f'Cluster {cluster_id}'] = {
                'size': total_in_cluster,
                'percent': round(total_in_cluster / len(X) * 100, 1),
                'breeds': breed_dist,
                'feature_means': feature_means
            }
        
        # Create the plot
        if len(selected_features) >= 2:
            # Create plot with original (non-scaled) data for better interpretability
            plot_data_original = pd.DataFrame(X, columns=selected_features)
            plot_data_original['Cluster'] = clusters

            feature_names = {
                'my': 'Mælkeydelse',
                'fatpct': 'Fedtprocent',
                'protpct': 'Proteinprocent',
                'lactpct': 'Laktoseprocent',
                'scc': 'Somatisk celletal'
            }

            hover_template = '<br>'.join([
                f'{feature_names[feat]}: %{{customdata[{i}]:.2f}}'
                for i, feat in enumerate(selected_features)
            ])
            hover_template = f'<b>Klynge %{{marker.color}}</b><br>' + hover_template

            # Create figure with go.Figure for better control
            colors = px.colors.qualitative.Set1[:k]
            fig = go.Figure()
            
            # Add each cluster as a separate trace
            for cluster_id in range(k):
                cluster_data = plot_data_original[plot_data_original['Cluster'] == cluster_id]
                fig.add_trace(go.Scatter(
                    x=cluster_data[selected_features[0]],
                    y=cluster_data[selected_features[1]],
                    mode='markers',
                    name=f'Klynge {cluster_id}',
                    marker=dict(
                        color=colors[cluster_id],
                        size=8,
                        opacity=0.7
                    ),
                    customdata=cluster_data[selected_features],
                    hovertemplate=f'<b>Klynge {cluster_id}</b><br>' + '<br>'.join([
                        f'{feature_names[feat]}: %{{customdata[{i}]:.2f}}'
                        for i, feat in enumerate(selected_features)
                    ]) + '<extra></extra>'
                ))
            
            # Update layout
            fig.update_layout(
                title=f'K-means Clustering Resultater (Silhouette Score: {sil_score:.3f})',
                xaxis_title=feature_names[selected_features[0]],
                yaxis_title=feature_names[selected_features[1]],
                showlegend=True,
                legend_title_text='Forklaring'
            )
            
            # Add cluster centers
            centers_original = scaler.inverse_transform(kmeans.cluster_centers_)
            centers_df = pd.DataFrame(centers_original, columns=selected_features)
            
            # Update layout with horizontal legend
            fig.update_layout(
                legend={
                    'orientation': 'h',
                    'yanchor': 'bottom',
                    'y': -0.2,
                    'xanchor': 'center',
                    'x': 0.5
                },
                margin=dict(t=50, b=100)  # Add more bottom margin for legend
            )
            
            # Add cluster centers as visible stars on top of data points
            # Collect all center coordinates
            center_x_all = []
            center_y_all = []
            hover_texts = []
            
            for i in range(k):
                cx = float(centers_df[selected_features[0]].iloc[i])
                cy = float(centers_df[selected_features[1]].iloc[i])
                center_x_all.append(cx)
                center_y_all.append(cy)
                hover_texts.append(f'<b>Klynge Centrum {i}</b><br>{feature_names[selected_features[0]]}: {cx:.2f}<br>{feature_names[selected_features[1]]}: {cy:.2f}')
            
            # Add centroids as black stars with yellow outline
            fig.add_trace(
                go.Scatter(
                    x=center_x_all,
                    y=center_y_all,
                    mode='markers',
                    marker=dict(
                        symbol='star',
                        size=20,  # Reduced to 20 pixels as requested
                        color='black',  # Black fill
                        line=dict(color='gold', width=2),  # Gold outline
                        opacity=1.0
                    ),
                    name='Centroids',  # Removed emoji to avoid duplicate symbols
                    showlegend=True,
                    hovertemplate='%{text}<extra></extra>',
                    text=hover_texts,
                    legendrank=1000  # Ensure it appears at the end of legend
                )
            )
            
            
            return jsonify({
                'plot': fig.to_json(),
                'success': True,
                'cluster_stats': cluster_stats,
                'feature_names': feature_names
            })
        
        return jsonify({
            'success': False,
            'error': 'Vælg venligst mindst 2 features'
        })
        
    except Exception as e:
        error_msg = str(e)
        print(f'Error occurred with features {selected_features} and k={k}')
        print(f'Error message: {error_msg}')
        print('Full traceback:', traceback.format_exc())
        return jsonify({
            'success': False,
            'error': f'Der opstod en fejl: {error_msg}'
        })

@app.route('/get_dataset_info')
def get_dataset_info():
    try:
        # Try Word document first, then PDF
        word_path = 'doBy.docx'
        pdf_path = 'doBy.pdf'
        
        if os.path.exists(word_path):
            # Read Word document and preserve order of elements
            doc = Document(word_path)
            html_content = ""
            
            # Process document elements in order using _element property
            for element in doc.element.body:
                if element.tag.endswith('p'):  # Paragraph
                    # Find corresponding paragraph object
                    for para in doc.paragraphs:
                        if para._element == element and para.text.strip():
                            html_content += f"<p>{para.text}</p>\n"
                            break
                elif element.tag.endswith('tbl'):  # Table
                    # Find corresponding table object
                    for table in doc.tables:
                        if table._element == element:
                            html_content += "<table>\n"
                            for i, row in enumerate(table.rows):
                                html_content += "<tr>\n"
                                for cell in row.cells:
                                    cell_text = cell.text.strip()
                                    if i == 0:  # First row as header
                                        html_content += f"<th>{cell_text}</th>\n"
                                    else:
                                        html_content += f"<td>{cell_text}</td>\n"
                                html_content += "</tr>\n"
                            html_content += "</table>\n"
                            break
            
            return jsonify({
                'success': True,
                'content': html_content,
                'is_html': True
            })
            
        elif os.path.exists(pdf_path):
            # Fallback to PDF
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            
            return jsonify({
                'success': True,
                'content': text
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Hverken Word dokument (doBy.docx) eller PDF fil (doBy.pdf) blev fundet'
            })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Fejl ved læsning af dokument: {str(e)}'
        })

@app.route('/get_guide_content')
def get_guide_content():
    try:
        # Read markdown file
        md_path = 'VEJLEDNING.md'
        if not os.path.exists(md_path):
            return jsonify({
                'success': False,
                'error': 'Vejledning fil ikke fundet'
            })
        
        with open(md_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        return jsonify({
            'success': True,
            'content': content
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Fejl ved læsning af vejledning: {str(e)}'
        })

if __name__ == '__main__':
    # Production mode: debug=False, use environment variable for port
    import os
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=False)
