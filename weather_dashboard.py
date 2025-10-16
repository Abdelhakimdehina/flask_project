from flask import Flask, render_template_string, request, jsonify
import requests
from datetime import datetime

weather_app = Flask(__name__)  # Using a different app name to avoid conflicts

# OpenWeatherMap API (Free tier - you'll need to get your own key)
API_KEY = '20e5c3e82d8ed6bcd22f6f62889de967'  # Get free key from https://openweathermap.org/api
BASE_URL = 'https://api.openweathermap.org/data/2.5'

@weather_app.route('/')
def weather_index():  # Using a different function name to avoid conflicts
    return render_template_string(DASHBOARD_TEMPLATE)

@weather_app.route('/api/weather')
def get_weather():
    city = request.args.get('city', '').strip()
    
    if not city:
        return jsonify({'error': 'City name is required'}), 400
    
    # Return demo data when API key is not set
    if API_KEY == 'YOUR_API_KEY_HERE':
        return jsonify({
            'current': {
                'city': f'{city} (Demo Data)',
                'temp': 22,
                'feels_like': 20,
                'humidity': 65,
                'pressure': 1013,
                'wind_speed': 3.5,
                'weather': 'Clear',
                'description': 'clear sky'
            },
            'forecast': [
                {'day': 'Monday', 'temp_max': 24, 'temp_min': 18, 'weather': 'Clear'},
                {'day': 'Tuesday', 'temp_max': 23, 'temp_min': 17, 'weather': 'Clouds'},
                {'day': 'Wednesday', 'temp_max': 21, 'temp_min': 16, 'weather': 'Rain'},
                {'day': 'Thursday', 'temp_max': 22, 'temp_min': 17, 'weather': 'Clouds'},
                {'day': 'Friday', 'temp_max': 25, 'temp_min': 19, 'weather': 'Clear'}
            ]
        })
        
    try:
        # Get current weather
        current_url = f'{BASE_URL}/weather'
        current_params = {
            'q': city,
            'appid': API_KEY,
            'units': 'metric'
        }
        
        current_response = requests.get(current_url, params=current_params, timeout=10)
        
        if current_response.status_code == 404:
            return jsonify({'error': 'City not found. Please check the spelling and try again.'}), 404
        elif current_response.status_code == 401:
            return jsonify({'error': 'Invalid API key. Please set up your OpenWeatherMap API key.'}), 401
        
        current_response.raise_for_status()
        current_data = current_response.json()
        
        # Get forecast
        forecast_url = f'{BASE_URL}/forecast'
        forecast_params = {
            'q': city,
            'appid': API_KEY,
            'units': 'metric'
        }
        
        forecast_response = requests.get(forecast_url, params=forecast_params, timeout=10)
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()
        
        # Process current weather
        current_weather = {
            'city': current_data['name'] + ', ' + current_data['sys']['country'],
            'temp': round(current_data['main']['temp']),
            'feels_like': round(current_data['main']['feels_like']),
            'humidity': current_data['main']['humidity'],
            'pressure': current_data['main']['pressure'],
            'wind_speed': round(current_data['wind']['speed'], 1),
            'weather': current_data['weather'][0]['main'],
            'description': current_data['weather'][0]['description']
        }
        
        # Process 5-day forecast
        forecast_list = []
        processed_days = set()
        
        for item in forecast_data['list']:
            date = datetime.fromtimestamp(item['dt'])
            day_name = date.strftime('%A')
            
            if day_name not in processed_days and date.hour in [12, 15]:
                forecast_list.append({
                    'day': day_name,
                    'temp_max': round(item['main']['temp_max']),
                    'temp_min': round(item['main']['temp_min']),
                    'weather': item['weather'][0]['main']
                })
                processed_days.add(day_name)
                
                if len(forecast_list) >= 5:
                    break
        
        return jsonify({
            'current': current_weather,
            'forecast': forecast_list
        })
        
    except requests.exceptions.Timeout:
        return jsonify({'error': 'Request timeout. Please try again.'}), 408
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Error fetching weather data: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

# HTML Template
DASHBOARD_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Weather Dashboard</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 3em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .search-box {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            margin-bottom: 30px;
        }
        
        .search-form {
            display: flex;
            gap: 10px;
        }
        
        .search-input {
            flex: 1;
            padding: 15px;
            font-size: 16px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            outline: none;
        }
        
        .search-input:focus {
            border-color: #667eea;
        }
        
        .search-btn {
            padding: 15px 30px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .search-btn:hover {
            background: #5568d3;
            transform: translateY(-2px);
        }
        
        .error-message {
            background: #fee;
            color: #c33;
            padding: 20px;
            border-radius: 10px;
            border: 1px solid #fcc;
            display: none;
            margin-bottom: 20px;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
            display: none;
        }
        
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .weather-card {
            background: white;
            border-radius: 15px;
            padding: 40px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            display: none;
            animation: fadeIn 0.5s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .current-weather {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 40px;
        }
        
        .weather-main {
            text-align: center;
        }
        
        .city-name {
            font-size: 2.5em;
            color: #333;
            margin-bottom: 10px;
        }
        
        .temperature {
            font-size: 4em;
            font-weight: bold;
            color: #667eea;
        }
        
        .description {
            font-size: 1.5em;
            color: #666;
            text-transform: capitalize;
        }
        
        .weather-details {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }
        
        .detail-item {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        
        .detail-label {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 5px;
        }
        
        .detail-value {
            font-size: 1.5em;
            font-weight: bold;
            color: #333;
        }
        
        .forecast-section {
            margin-top: 40px;
        }
        
        .forecast-title {
            font-size: 1.8em;
            color: #333;
            margin-bottom: 20px;
            text-align: center;
        }
        
        .forecast-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
        }
        
        .forecast-item {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            transition: transform 0.3s;
        }
        
        .forecast-item:hover {
            transform: translateY(-5px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        
        .forecast-day {
            font-weight: bold;
            color: #667eea;
            margin-bottom: 10px;
        }
        
        .forecast-temp {
            font-size: 1.2em;
            color: #333;
        }
        
        .popular-cities {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            justify-content: center;
            margin-top: 15px;
        }
        
        .city-chip {
            padding: 8px 15px;
            background: #f0f0f0;
            border-radius: 20px;
            cursor: pointer;
            transition: all 0.3s;
            font-size: 0.9em;
        }
        
        .city-chip:hover {
            background: #667eea;
            color: white;
        }
        
        @media (max-width: 768px) {
            .current-weather {
                grid-template-columns: 1fr;
            }
            
            .weather-details {
                grid-template-columns: 1fr;
            }
            
            .header h1 {
                font-size: 2em;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌤️ Weather Dashboard</h1>
            <p>Get real-time weather information for any city</p>
        </div>
        
        <div class="search-box">
            <form class="search-form" onsubmit="searchWeather(event)">
                <input type="text" id="cityInput" class="search-input" placeholder="Enter city name (e.g., London, Paris, Tokyo)" required>
                <button type="submit" class="search-btn">Search</button>
            </form>
            <div class="popular-cities">
                <span style="color: #666; margin-right: 10px;">Popular:</span>
                <div class="city-chip" onclick="quickSearch('London')">London</div>
                <div class="city-chip" onclick="quickSearch('New York')">New York</div>
                <div class="city-chip" onclick="quickSearch('Tokyo')">Tokyo</div>
                <div class="city-chip" onclick="quickSearch('Paris')">Paris</div>
                <div class="city-chip" onclick="quickSearch('Dubai')">Dubai</div>
            </div>
        </div>
        
        <div class="error-message" id="errorMessage"></div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p style="margin-top: 20px; color: white;">Loading weather data...</p>
        </div>
        
        <div class="weather-card" id="weatherCard">
            <div class="current-weather">
                <div class="weather-main">
                    <h2 class="city-name" id="cityName"></h2>
                    <div class="weather-icon" id="weatherIcon"></div>
                    <div class="temperature" id="temperature"></div>
                    <div class="description" id="description"></div>
                </div>
                
                <div class="weather-details">
                    <div class="detail-item">
                        <div class="detail-label">Feels Like</div>
                        <div class="detail-value" id="feelsLike"></div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Humidity</div>
                        <div class="detail-value" id="humidity"></div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Wind Speed</div>
                        <div class="detail-value" id="windSpeed"></div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Pressure</div>
                        <div class="detail-value" id="pressure"></div>
                    </div>
                </div>
            </div>
            
            <div class="forecast-section">
                <h3 class="forecast-title">5-Day Forecast</h3>
                <div class="forecast-grid" id="forecastGrid"></div>
            </div>
        </div>
    </div>
    
    <script>
        const weatherIcons = {
            'Clear': '☀️',
            'Clouds': '☁️',
            'Rain': '🌧️',
            'Drizzle': '🌦️',
            'Thunderstorm': '⛈️',
            'Snow': '❄️',
            'Mist': '🌫️',
            'Smoke': '🌫️',
            'Haze': '🌫️',
            'Dust': '🌫️',
            'Fog': '🌫️',
            'Sand': '🌫️',
            'Ash': '🌫️',
            'Squall': '💨',
            'Tornado': '🌪️'
        };
        
        function searchWeather(event) {
            event.preventDefault();
            const city = document.getElementById('cityInput').value;
            getWeather(city);
        }
        
        function quickSearch(city) {
            document.getElementById('cityInput').value = city;
            getWeather(city);
        }
        
        async function getWeather(city) {
            const errorMessage = document.getElementById('errorMessage');
            const loading = document.getElementById('loading');
            const weatherCard = document.getElementById('weatherCard');
            
            errorMessage.style.display = 'none';
            weatherCard.style.display = 'none';
            loading.style.display = 'block';
            
            try {
                const response = await fetch(`/api/weather?city=${encodeURIComponent(city)}`);
                const data = await response.json();
                
                if (!response.ok) {
                    throw new Error(data.error || 'Failed to fetch weather data');
                }
                
                displayWeather(data);
                loading.style.display = 'none';
                weatherCard.style.display = 'block';
                
            } catch (error) {
                loading.style.display = 'none';
                errorMessage.textContent = error.message;
                errorMessage.style.display = 'block';
            }
        }
        
        function displayWeather(data) {
            const current = data.current;
            
            // Update current weather
            document.getElementById('cityName').textContent = current.city;
            document.getElementById('temperature').textContent = `${current.temp}°C`;
            document.getElementById('weatherIcon').textContent = weatherIcons[current.weather] || '🌤️';
            document.getElementById('description').textContent = current.description;
            document.getElementById('feelsLike').textContent = `${current.feels_like}°C`;
            document.getElementById('humidity').textContent = `${current.humidity}%`;
            document.getElementById('windSpeed').textContent = `${current.wind_speed} m/s`;
            document.getElementById('pressure').textContent = `${current.pressure} hPa`;
            
            // Update forecast
            const forecastGrid = document.getElementById('forecastGrid');
            forecastGrid.innerHTML = data.forecast.map(forecast => `
                <div class="forecast-item">
                    <div class="forecast-day">${forecast.day}</div>
                    <div class="forecast-icon">${weatherIcons[forecast.weather] || '🌤️'}</div>
                    <div class="forecast-temp">
                        <span style="color: #dc3545;">${forecast.temp_max}°C</span>
                        <span style="color: #666"> / </span>
                        <span style="color: #0d6efd;">${forecast.temp_min}°C</span>
                    </div>
                </div>
            `).join('');
        }
        
        // Optional: Load weather for a default city
        //window.onload = () => quickSearch('London');
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌤️  WEATHER DASHBOARD")
    print("="*60)
    print("\n📝 SETUP INSTRUCTIONS:")
    print("1. Get FREE API key from: https://openweathermap.org/api")
    print(f"2. Current API key: {API_KEY}")
    print("3. Install required package: pip install requests")
    print("\n⚠️  Running with OpenWeatherMap API")
    print("="*60 + "\n")
    
    weather_app.run(debug=True, use_reloader=True, reloader_type='stat')