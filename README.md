# People Search & Location Intelligence System

A comprehensive web application that searches multiple public records, social media platforms, and search engines to find information about individuals, then uses machine learning to predict their likely locations and patterns.

## Features

### 🔍 **Multi-Source Search Engine**
- **10+ Search Engines**: Google, DuckDuckGo, Bing, Yahoo, StartPage, Qwant, SwissCows, SearX, Yandex, Dogpile
- **Social Media Integration**: Facebook, Twitter, LinkedIn, Instagram, TikTok, YouTube, Reddit, Pinterest, Snapchat, Telegram
- **Public Records**: Whitepages, BeenVerified, PeopleFinders, Spokeo, Intelius, InstantCheckmate, TruthFinder, PeekYou, Wink, FamilySearch

### 🤖 **Machine Learning Prediction System**
- **Pattern Recognition**: Analyzes search results to identify behavioral patterns
- **Location Prediction**: Predicts likely locations based on day and time
- **Probability Scoring**: Provides confidence levels for each prediction
- **Adaptive Learning**: Model improves with more search data

### 📊 **Advanced Analytics**
- **Real-time Statistics**: Shows results count from each source category
- **Search History**: Maintains database of previous searches
- **Result Visualization**: Interactive charts and progress indicators
- **Data Export**: Export results for further analysis

### 🎨 **Modern User Interface**
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Dark Theme**: Professional interface with glassmorphism effects
- **Interactive Tabs**: Organized results by category
- **Loading States**: Smooth animations and progress indicators

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Modern web browser

### Step 1: Clone or Download
```bash
# If using git
git clone <repository-url>
cd people-search-system

# Or download and extract the files
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application
```bash
python app.py
```

### Step 4: Access the Application
Open your web browser and navigate to:
```
http://localhost:8000
```

## Usage Guide

### Basic Search
1. **Enter Required Information**:
   - Last Known Name: The person's full name
   - Last Known City: City where the person was last known to be
2. **Optional Information**:
   - Age: Approximate age for better filtering
3. **Click "Start Comprehensive Search"**

### Understanding Results

#### 📈 **Statistics Cards**
- Shows total results from each category
- Real-time updates as search progresses
- Visual indicators with icons and colors

#### 🗺️ **Location Predictions**
- **ML Enhanced**: Predictions using machine learning
- **Time-based**: Day and time predictions
- **Probability Scores**: Likelihood percentage
- **Confidence Levels**: Data reliability indicator

#### 📱 **Social Media Results**
- Grouped by platform
- Direct links to profiles
- Profile descriptions when available

#### 📋 **Public Records**
- Background check services
- Address and phone information
- Family and relationship data

#### 🔍 **Search Engine Results**
- General web mentions
- News articles
- Blog posts and forums

### Advanced Features

#### Machine Learning Training
1. Perform several searches to build historical data
2. Click the "Train ML" button in the navigation
3. Wait for training completion
4. Future predictions will be more accurate

#### Search History
- Click "History" in navigation to view past searches
- Click any history item to reload that search
- Automatic local storage of search parameters

#### Keyboard Shortcuts
- `Ctrl/Cmd + Enter`: Submit search form
- `Escape`: Clear results and return to search form

## Technical Architecture

### Backend (Flask API)
```
app.py - Main application server
├── PeopleSearchEngine - Search orchestration
├── LocationPredictor - ML prediction system
├── Database layer - SQLite for data persistence
└── API endpoints - RESTful services
```

### Frontend (HTML/CSS/JavaScript)
```
templates/index.html - Main interface
static/app.js - Interactive functionality
├── Search form handling
├── Results visualization
├── History management
└── API communication
```

### Database Schema
```sql
searches - Main search records
├── id, search_hash, name, age, city
├── search_date, results
└── metadata

location_predictions - ML predictions
├── search_id, location, day_of_week
├── time_range, probability, confidence
└── prediction metadata
```

## API Endpoints

### POST /api/search
**Description**: Perform comprehensive search
**Body**: 
```json
{
  "name": "John Doe",
  "age": "35",
  "city": "New York"
}
```

**Response**:
```json
{
  "status": "success",
  "search_data": {...},
  "predictions": [...],
  "total_results": {...}
}
```

### GET /api/history
**Description**: Get search history
**Response**: Array of historical searches

### POST /api/train_ml
**Description**: Train machine learning model
**Response**: Training status and metrics

## Machine Learning Model

### Algorithm: Random Forest Classifier
- **Features**: Age, name length, city length, result counts, content analysis
- **Target**: Location categories (Home, Work, Social Venue, Public Space)
- **Training Data**: Historical search results and patterns
- **Performance**: Improves with more data points

### Prediction Logic
1. **Feature Extraction**: Analyzes search result patterns
2. **Time Analysis**: Considers day-of-week and time patterns
3. **Social Activity**: Weights social media presence
4. **Stability Factors**: Considers public records availability

## Security & Privacy

### Data Protection
- Local SQLite database (no cloud storage)
- Search result caching for performance
- Optional data deletion capabilities

### Rate Limiting
- Built-in delays between search requests
- Respectful crawling practices
- User-Agent rotation for search engines

### Compliance
- Public information only
- No private data collection
- User consent-based search

## Performance Optimization

### Caching Strategy
- Search result hashing
- Database query optimization
- Frontend data persistence

### Search Optimization
- Parallel search engine queries
- Result filtering and deduplication
- Progressive loading of results

## Troubleshooting

### Common Issues

#### Search Returns No Results
- Check name spelling accuracy
- Try different city variations
- Verify internet connectivity
- Check if search engines are blocking requests

#### Machine Learning Not Working
- Need at least 10+ searches for training
- Check database connection
- Verify scikit-learn installation

#### Slow Performance
- Reduce concurrent search engines
- Clear search history database
- Check system resources

### Error Messages
- **Network Error**: Check internet connection
- **Search Failed**: Try again with different parameters
- **ML Training Failed**: Need more historical data

## Development

### Adding New Search Engines
1. Add URL to `search_engines` list in `PeopleSearchEngine`
2. Update source extraction logic
3. Add icon mapping in frontend

### Extending ML Model
1. Add new features to `prepare_training_data()`
2. Modify prediction logic in `predict_locations()`
3. Update frontend visualization

### Customizing UI
1. Modify CSS variables in `index.html`
2. Add new components to `app.js`
3. Update Bootstrap theme colors

## License

This software is for educational and research purposes. Users are responsible for complying with local laws and terms of service of search engines and websites.

## Disclaimer

- Use responsibly and ethically
- Respect privacy and terms of service
- Results are based on publicly available information
- Machine learning predictions are probabilistic, not certain
- Not for illegal or harmful activities

## Support

For technical issues or questions:
1. Check this README first
2. Review error logs in console
3. Verify all dependencies are installed
4. Test with different search parameters

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Framework**: Flask + Bootstrap 5 + scikit-learn
