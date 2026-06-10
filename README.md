# Python Utilities

These are small Python tools that I made while learning how to automate computer tasks.
Each script here solves problems like cleaning files, organizing folders, converting data formats, or making everyday information feel more personal.

## Tools

1. `clean_duplicates.py`  
   Removes duplicate files in a folder by comparing file names and sizes.

2. `convert_logs.py`  
   Turns text log files into CSV format for easier reading and analysis.

3. `system_health_monitor.py`  
   Checks CPU, memory, and disk space usage and saves a report to a log file.  
   Made this while learning how to monitor system performance with Python.

4. `romantic_weather_app.py`  
   A niche command-line weather app called **Love Forecast**. It fetches live weather with the free Open-Meteo API and turns the forecast into a romantic date idea, outfit hint, pocket surprise, meaningful ritual, and personalized love note for your girlfriend. It also has a stable demo mode so you can preview the experience without making a network request.

5. `index.html` + `app.js`<br>
   A polished installable iPhone web app called **Amor Forecast**. It is written directly to her with personal details from Colombia, Puerto Rico, the German train where you met, Europe-to-Greece memories, WSU greenhouse work, beans, Pullman, and your baby on the way. It uses Open-Meteo live weather, geolocation, city search, and an offline preview through a service worker.

## Amor Forecast iPhone app preview

Run the installable web app locally:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000` on a phone or browser. Live weather works through Open-Meteo in the browser and does not require an API key.

To put it on her iPhone as an app, deploy this repository to an HTTPS host such as GitHub Pages, Netlify, or Vercel. On her iPhone, open the deployed URL in Safari, tap **Share**, and choose **Add to Home Screen**.

Run the web app checks:

```bash
npm test
```

## Romantic Weather App examples

Preview the app without using the network:

```bash
python romantic_weather_app.py --demo --name "Luna" "Portland"
```

Fetch live weather for a real place:

```bash
python romantic_weather_app.py "Paris" --name "my sunshine"
```

Use metric units instead of the default US-friendly imperial units:

```bash
python romantic_weather_app.py --demo --unit metric --name "Luna" "Portland"
```

Run the automated checks for the app:

```bash
python -m unittest test_romantic_weather_app.py
```

## Clone

```bash
git clone https://github.com/rgvazava/python-utilities.git
```
