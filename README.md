# Movie Data Analysis Project

## Overview
This project is a comprehensive movie data analysis tool that fetches movie data from the TMDB API, processes it, and provides various analytical insights and visualizations. It's designed to help users understand movie performance metrics, trends, and relationships in the film industry.

## Features

- **Data Collection**: Fetches movie data from TMDB API using movie IDs
- **Data Cleaning & Transformation**: Processes raw API data into a structured format
- **Performance Analysis**: Provides various KPIs and rankings for movies
- **Advanced Search**: Allows complex queries combining genres, actors, and directors
- **Franchise Analysis**: Compares franchise vs standalone movie performance
- **Director Rankings**: Identifies top directors based on various metrics
- **Visualizations**: Generates insightful visual representations of the data

## Prerequisites

- Python 3.8+
- TMDB API key
- Required Python packages (see `requirements.txt`)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Movie-Data-Analysis
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   Create a `.env` file in the project root and add your TMDB API key:
   ```
   TMDB_API_KEY=your_api_key_here
   ```

## Usage

Run the main script:
```bash
python main.py
```

The script will:
1. Fetch movie data from TMDB API
2. Clean and process the data
3. Generate analysis reports
4. Create visualizations

## Project Structure

- `main.py`: Main entry point of the application
- `api.py`: Handles TMDB API interactions
- `transformer.py`: Data cleaning and transformation logic
- `analyzer.py`: Data analysis and KPI calculations
- `visualizer.py`: Data visualization functions
- `constants.py`: Contains constant values like movie IDs
- `requirements.txt`: Project dependencies

## Documentation

For detailed documentation about the project's functionality, data processing pipeline, and analysis methods, please see [DOCUMENTATION.md](DOCUMENTATION.md).

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
