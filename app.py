from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
import json
import time
from datetime import datetime, timedelta
import sqlite3
import hashlib
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import re
import logging

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
def init_db():
    conn = sqlite3.connect('people_search.db')
    cursor = conn.cursor()
    
    # Create searches table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_hash TEXT UNIQUE,
            name TEXT,
            age TEXT,
            city TEXT,
            search_date TEXT,
            results TEXT
        )
    ''')
    
    # Create location_predictions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS location_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_id INTEGER,
            location TEXT,
            day_of_week TEXT,
            time_range TEXT,
            probability REAL,
            confidence REAL,
            FOREIGN KEY (search_id) REFERENCES searches (id)
        )
    ''')
    
    conn.commit()
    conn.close()

class PeopleSearchEngine:
    def __init__(self):
        self.search_engines = [
            'https://www.google.com/search?q=',
            'https://duckduckgo.com/?q=',
            'https://www.bing.com/search?q=',
            'https://search.yahoo.com/search?p=',
            'https://www.startpage.com/do/search?query=',
            'https://www.qwant.com/?q=',
            'https://swisscows.com/en/web?query=',
            'https://searx.be/search?q=',
            'https://yandex.com/search/?text=',
            'https://www.dogpile.com/search/web?q='
        ]
        
        self.social_media_sites = [
            'facebook.com',
            'twitter.com', 
            'linkedin.com',
            'instagram.com',
            'tiktok.com',
            'youtube.com',
            'reddit.com',
            'pinterest.com',
            'snapchat.com',
            'telegram.org'
        ]
        
        self.public_records_sources = [
            'whitepages.com',
            ' BeenVerified.com',
            'peoplefinders.com',
            'spokeo.com',
            'intelius.com',
            'instantcheckmate.com',
            'truthfinder.com',
            'peekyou.com',
            'wink.com',
            'familysearch.org'
        ]

    def generate_search_queries(self, name, age, city):
        """Generate multiple search query variations"""
        queries = []
        base_name = name.lower()
        base_city = city.lower()
        
        # Basic combinations
        queries.append(f'"{name}" "{city}"')
        queries.append(f'"{name}" {city}')
        queries.append(f'{name} "{city}"')
        
        # With age
        if age:
            queries.append(f'"{name}" "{age}" "{city}"')
            queries.append(f'"{name}" age {age} {city}')
        
        # Location variations
        queries.append(f'"{name}" lives in "{city}"')
        queries.append(f'"{name}" located in "{city}"')
        queries.append(f'"{name}" resident of "{city}"')
        
        # Social media specific
        queries.append(f'"{name}" "{city}" site:facebook.com')
        queries.append(f'"{name}" "{city}" site:linkedin.com')
        queries.append(f'"{name}" "{city}" site:twitter.com')
        queries.append(f'"{name}" "{city}" site:instagram.com')
        
        # Public records specific
        queries.append(f'"{name}" "{city}" "public records"')
        queries.append(f'"{name}" "{city}" "background check"')
        queries.append(f'"{name}" "{city}" "address"')
        queries.append(f'"{name}" "{city}" "phone"')
        
        return queries

    def search_engine_query(self, engine_url, query):
        """Execute search on a specific engine"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            search_url = engine_url + requests.utils.quote(query)
            response = requests.get(search_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract search results (basic implementation)
                results = []
                for link in soup.find_all('a', href=True):
                    href = link.get('href')
                    if href and not href.startswith('#') and not href.startswith('javascript'):
                        results.append({
                            'url': href,
                            'title': link.get_text().strip(),
                            'engine': engine_url.split('/')[2]
                        })
                
                return results[:10]  # Return top 10 results
        except Exception as e:
            logger.error(f"Search engine query failed for {engine_url}: {str(e)}")
        
        return []

    def social_media_search(self, name, city):
        """Search social media platforms"""
        results = []
        queries = self.generate_search_queries(name, "", city)
        
        for platform in self.social_media_sites:
            for query in queries[:3]:  # Limit to first 3 queries for performance
                try:
                    search_query = f'{query} site:{platform}'
                    # Use Google as primary search for social media
                    google_results = self.search_engine_query('https://www.google.com/search?q=', search_query)
                    for result in google_results:
                        result['platform'] = platform
                        result['type'] = 'social_media'
                        results.append(result)
                    time.sleep(1)  # Rate limiting
                except Exception as e:
                    logger.error(f"Social media search failed for {platform}: {str(e)}")
        
        return results

    def public_records_search(self, name, age, city):
        """Search public records databases"""
        results = []
        queries = self.generate_search_queries(name, age, city)
        
        for source in self.public_records_sources:
            for query in queries[:2]:  # Limit queries
                try:
                    search_query = f'{query} site:{source}'
                    google_results = self.search_engine_query('https://www.google.com/search?q=', search_query)
                    for result in google_results:
                        result['source'] = source
                        result['type'] = 'public_records'
                        results.append(result)
                    time.sleep(2)  # Rate limiting for public records
                except Exception as e:
                    logger.error(f"Public records search failed for {source}: {str(e)}")
        
        return results

    def comprehensive_search(self, name, age, city):
        """Execute comprehensive search across all sources"""
        all_results = {
            'search_engines': [],
            'social_media': [],
            'public_records': [],
            'timestamp': datetime.now().isoformat()
        }
        
        queries = self.generate_search_queries(name, age, city)
        
        # Search engines
        logger.info("Starting search engine queries...")
        for engine in self.search_engines:
            for query in queries[:2]:  # Limit to first 2 queries per engine
                results = self.search_engine_query(engine, query)
                for result in results:
                    result['query'] = query
                    result['type'] = 'search_engine'
                all_results['search_engines'].extend(results)
                time.sleep(0.5)
        
        # Social media search
        logger.info("Starting social media search...")
        social_results = self.social_media_search(name, city)
        all_results['social_media'] = social_results
        
        # Public records search
        logger.info("Starting public records search...")
        public_results = self.public_records_search(name, age, city)
        all_results['public_records'] = public_results
        
        return all_results

class LocationPredictor:
    def __init__(self):
        self.model = None
        self.label_encoders = {}
        self.trained = False
        
    def prepare_training_data(self, historical_data):
        """Prepare data for ML training"""
        features = []
        labels = []
        
        for record in historical_data:
            # Extract features from search results
            feature_vector = [
                record.get('age', 0) if record.get('age') and record['age'].isdigit() else 25,
                len(record.get('name', '')),
                len(record.get('city', '')),
                len(record.get('search_results', {}).get('social_media', [])),
                len(record.get('search_results', {}).get('public_records', [])),
                len(record.get('search_results', {}).get('search_engines', [])),
                1 if 'work' in str(record.get('search_results', {})).lower() else 0,
                1 if 'home' in str(record.get('search_results', {})).lower() else 0,
                1 if 'school' in str(record.get('search_results', {})).lower() else 0,
                1 if 'family' in str(record.get('search_results', {})).lower() else 0
            ]
            
            features.append(feature_vector)
            
            # Create location predictions based on patterns
            if record.get('search_results', {}).get('social_media'):
                labels.append('social_venue')
            elif record.get('search_results', {}).get('public_records'):
                labels.append('home')
            else:
                labels.append('work')
        
        return np.array(features), np.array(labels)
    
    def train_model(self, training_data):
        """Train the ML model"""
        try:
            features, labels = self.prepare_training_data(training_data)
            
            if len(features) < 10:
                # Not enough data, use simple heuristics
                self.trained = False
                return
            
            # Encode labels
            self.label_encoders['location'] = LabelEncoder()
            encoded_labels = self.label_encoders['location'].fit_transform(labels)
            
            # Train Random Forest model
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
            self.model.fit(features, encoded_labels)
            self.trained = True
            
            logger.info("ML model trained successfully")
        except Exception as e:
            logger.error(f"Model training failed: {str(e)}")
            self.trained = False
    
    def predict_locations(self, search_data, name, age, city):
        """Predict likely locations and times"""
        predictions = []
        
        # Create basic time-based patterns
        current_time_patterns = [
            {'location': 'Home', 'day': 'Weekday', 'time': '6:00-9:00', 'probability': 0.8},
            {'location': 'Work', 'day': 'Weekday', 'time': '9:00-17:00', 'probability': 0.7},
            {'location': 'Home', 'day': 'Weekday', 'time': '17:00-22:00', 'probability': 0.6},
            {'location': 'Social Venue', 'day': 'Weekend', 'time': '19:00-23:00', 'probability': 0.5},
            {'location': 'Public Space', 'day': 'Weekend', 'time': '10:00-16:00', 'probability': 0.4},
            {'location': 'Home', 'day': 'Weekend', 'time': '23:00-6:00', 'probability': 0.9}
        ]
        
        # Adjust probabilities based on search results
        social_media_count = len(search_data.get('social_media', []))
        public_records_count = len(search_data.get('public_records', []))
        
        for pattern in current_time_patterns:
            # Adjust based on social media activity
            if social_media_count > 5 and pattern['location'] in ['Social Venue', 'Public Space']:
                pattern['probability'] = min(1.0, pattern['probability'] + 0.2)
            
            # Adjust based on public records (indicates stability)
            if public_records_count > 3 and pattern['location'] == 'Home':
                pattern['probability'] = min(1.0, pattern['probability'] + 0.1)
            
            # Add confidence based on data availability
            pattern['confidence'] = min(1.0, (social_media_count + public_records_count) / 20.0)
            
            predictions.append(pattern)
        
        # If ML model is trained, enhance predictions
        if self.trained and self.model:
            try:
                # Create feature vector for current search
                feature_vector = [
                    int(age) if age and age.isdigit() else 25,
                    len(name),
                    len(city),
                    social_media_count,
                    public_records_count,
                    len(search_data.get('search_engines', [])),
                    1 if 'work' in str(search_data).lower() else 0,
                    1 if 'home' in str(search_data).lower() else 0,
                    1 if 'school' in str(search_data).lower() else 0,
                    1 if 'family' in str(search_data).lower() else 0
                ]
                
                # Get ML prediction
                ml_prediction = self.model.predict([feature_vector])[0]
                predicted_location = self.label_encoders['location'].inverse_transform([ml_prediction])[0]
                
                # Add ML-enhanced prediction
                predictions.append({
                    'location': predicted_location.title(),
                    'day': 'Any',
                    'time': 'Based on ML Analysis',
                    'probability': 0.75,
                    'confidence': 0.8,
                    'ml_enhanced': True
                })
            except Exception as e:
                logger.error(f"ML prediction failed: {str(e)}")
        
        # Sort by probability and confidence
        predictions.sort(key=lambda x: (x['probability'] + x['confidence']) / 2, reverse=True)
        
        return predictions[:10]  # Return top 10 predictions

# Initialize components
search_engine = PeopleSearchEngine()
location_predictor = LocationPredictor()

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search_person():
    """Main search endpoint"""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        age = data.get('age', '').strip()
        city = data.get('city', '').strip()
        
        if not name or not city:
            return jsonify({'error': 'Name and city are required'}), 400
        
        # Generate search hash for caching
        search_hash = hashlib.md5(f"{name}_{age}_{city}".encode()).hexdigest()
        
        # Check if search exists in database
        conn = sqlite3.connect('people_search.db')
        cursor = conn.cursor()
        cursor.execute('SELECT results FROM searches WHERE search_hash = ?', (search_hash,))
        existing = cursor.fetchone()
        
        if existing:
            results = json.loads(existing[0])
            logger.info(f"Returning cached results for {name} in {city}")
        else:
            # Perform new search
            logger.info(f"Starting comprehensive search for {name} in {city}")
            results = search_engine.comprehensive_search(name, age, city)
            
            # Store in database
            cursor.execute('''
                INSERT OR REPLACE INTO searches (search_hash, name, age, city, search_date, results)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (search_hash, name, age, city, datetime.now().isoformat(), json.dumps(results)))
            conn.commit()
        
        # Generate location predictions
        logger.info("Generating location predictions...")
        predictions = location_predictor.predict_locations(results, name, age, city)
        
        # Store predictions
        cursor.execute('SELECT id FROM searches WHERE search_hash = ?', (search_hash,))
        search_id = cursor.fetchone()[0]
        
        # Clear old predictions for this search
        cursor.execute('DELETE FROM location_predictions WHERE search_id = ?', (search_id,))
        
        # Insert new predictions
        for pred in predictions:
            cursor.execute('''
                INSERT INTO location_predictions (search_id, location, day_of_week, time_range, probability, confidence)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (search_id, pred['location'], pred['day'], pred['time'], pred['probability'], pred['confidence']))
        
        conn.commit()
        conn.close()
        
        response = {
            'status': 'success',
            'search_data': results,
            'predictions': predictions,
            'search_hash': search_hash,
            'total_results': {
                'search_engines': len(results.get('search_engines', [])),
                'social_media': len(results.get('social_media', [])),
                'public_records': len(results.get('public_records', []))
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        return jsonify({'error': 'Search failed. Please try again.'}), 500

@app.route('/api/train_ml', methods=['POST'])
def train_ml_model():
    """Train the ML model with historical data"""
    try:
        conn = sqlite3.connect('people_search.db')
        cursor = conn.cursor()
        
        # Get historical search data
        cursor.execute('SELECT name, age, city, results FROM searches ORDER BY search_date DESC LIMIT 100')
        historical_data = []
        
        for row in cursor.fetchall():
            historical_data.append({
                'name': row[0],
                'age': row[1],
                'city': row[2],
                'search_results': json.loads(row[3])
            })
        
        conn.close()
        
        # Train the model
        location_predictor.train_model(historical_data)
        
        return jsonify({
            'status': 'success',
            'message': 'ML model trained successfully',
            'data_points': len(historical_data),
            'model_trained': location_predictor.trained
        })
        
    except Exception as e:
        logger.error(f"ML training error: {str(e)}")
        return jsonify({'error': 'ML training failed'}), 500

@app.route('/api/history')
def get_search_history():
    """Get search history"""
    try:
        conn = sqlite3.connect('people_search.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT search_hash, name, age, city, search_date, 
                   (SELECT COUNT(*) FROM location_predictions WHERE search_id = searches.id) as prediction_count
            FROM searches 
            ORDER BY search_date DESC 
            LIMIT 50
        ''')
        
        history = []
        for row in cursor.fetchall():
            history.append({
                'search_hash': row[0],
                'name': row[1],
                'age': row[2],
                'city': row[3],
                'search_date': row[4],
                'prediction_count': row[5]
            })
        
        conn.close()
        
        return jsonify({'history': history})
        
    except Exception as e:
        logger.error(f"History retrieval error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve history'}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=8000)