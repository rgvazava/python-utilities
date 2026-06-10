const GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search";
const FORECAST_URL = "https://api.open-meteo.com/v1/forecast";
const PULLMAN = { name: "Pullman, Washington", latitude: 46.7313, longitude: -117.1796 };

const weatherCodes = {
  0: { text: "clear sky", icon: "☀️", mood: "clear" },
  1: { text: "mostly clear", icon: "🌤️", mood: "clear" },
  2: { text: "partly cloudy", icon: "⛅", mood: "cloudy" },
  3: { text: "cloudy", icon: "☁️", mood: "cloudy" },
  45: { text: "misty", icon: "🌫️", mood: "mist" },
  48: { text: "frosty fog", icon: "🌫️", mood: "mist" },
  51: { text: "light drizzle", icon: "🌦️", mood: "rain" },
  53: { text: "drizzle", icon: "🌦️", mood: "rain" },
  55: { text: "steady drizzle", icon: "🌧️", mood: "rain" },
  61: { text: "light rain", icon: "🌧️", mood: "rain" },
  63: { text: "rain", icon: "🌧️", mood: "rain" },
  65: { text: "heavy rain", icon: "🌧️", mood: "rain" },
  71: { text: "light snow", icon: "❄️", mood: "snow" },
  73: { text: "snow", icon: "❄️", mood: "snow" },
  75: { text: "heavy snow", icon: "❄️", mood: "snow" },
  80: { text: "passing showers", icon: "🌦️", mood: "rain" },
  81: { text: "showers", icon: "🌧️", mood: "rain" },
  82: { text: "heavy showers", icon: "⛈️", mood: "storm" },
  95: { text: "thunderstorms", icon: "⛈️", mood: "storm" }
};

const copy = {
  clear: {
    title: "The sun is showing off for you.",
    note: "Mi amor, today the light is doing what I try to do every day: find you, warm you, and remind you that you are chosen. Somewhere between Colombia, Puerto Rico, Germany, Greece, Pullman, and this little family we are growing, you became my favorite place on earth.",
    greenhouse: "Give the beans a bright little pep talk. They are being led by a woman who knows how to make living things climb toward the light.",
    caribbean: "Play something with Puerto Rican sun in it while you get ready. Let the day remember your rhythm.",
    date: "Tonight: a golden-hour walk, one hand on your belly if she wants, one hand in yours, and a tiny toast to the baby who already has the best mamá."
  },
  cloudy: {
    title: "The clouds made the day softer for you.",
    note: "Mi amor, cloudy days feel like that train in Germany: the world moving around us, a window beside us, and somehow my whole life changing in the quiet. You are my soft landing, my brave greenhouse queen, and my favorite almost-mamá.",
    greenhouse: "Check the leaves like they are little love letters. Even under cloud cover, your greenhouse knows who keeps it thriving.",
    caribbean: "Make the gray sky jealous: wear one warm color, hum one song from home, and carry San Juan brightness into Pullman.",
    date: "Tonight: café-style dinner at home, a candle, and one story from Europe we never want to forget."
  },
  rain: {
    title: "The rain is writing you a love song.",
    note: "Mi amor, if the rain follows you today, let it be proof that the world knows you help things grow. Beans, greenhouses, our love, our baby, me. You have been turning ordinary weather into miracles since the day I met you on that train.",
    greenhouse: "Rain day reminder: you and the plants both deserve gentleness. Check moisture, then check your own shoulders and unclench them.",
    caribbean: "Let the rain sound like a Caribbean afternoon. Warm drink, soft music, and no rushing your beautiful heart.",
    date: "Tonight: blanket fort, soup or arepas, and a voice note to our baby about the first trip mamá and dad took across Europe."
  },
  snow: {
    title: "The snow is making Pullman look like a promise.",
    note: "Mi amor, snow makes everything quiet enough to hear what matters: I love you, I am proud of you, and I cannot believe we get to become parents together. From a German train to a Greek ending to this white little chapter, I would choose you again.",
    greenhouse: "The greenhouse is your tropical rebellion today. Step inside and remember: you know how to keep life warm when the world gets cold.",
    caribbean: "Wear your warmest coat, but keep Puerto Rico in the playlist. Winter does not get to steal your sunshine.",
    date: "Tonight: hot chocolate, baby-name daydreams, and one picture of the snow saved for our family archive."
  },
  storm: {
    title: "The storm can be loud; our love can be louder.",
    note: "Mi amor, storms remind me how protective love can feel. I want to be your safe room, your charged phone, your warm food, your ride home, your calm. You carry so much life for the greenhouse, for WSU, for us, and now for our baby. Let me carry some of today with you.",
    greenhouse: "Safety first, greenhouse queen. Secure what needs securing, then let the rest wait. You matter more than any task list.",
    caribbean: "If thunder talks, answer with music. A tiny kitchen dance counts as weather protection.",
    date: "Tonight: phones charged, candles ready, comfort food, and a list called 'Everything we have already survived together.'"
  },
  mist: {
    title: "The mist turned the morning into a movie scene.",
    note: "Mi amor, the fog feels like the beginning of us: a little mysterious, a little cinematic, and somehow leading exactly where we needed to go. I still see that train, Europe passing by, and you becoming the person I wanted every destination to include.",
    greenhouse: "Mist day: look for tiny details on the leaves. Your work is science, but the way you care for living things is poetry.",
    caribbean: "Carry a little island color today. The fog can blur the road, but it cannot blur who you are.",
    date: "Tonight: a slow walk, one photo that looks like a memory, and a promise for the next place we will take our baby someday."
  }
};

const $ = (id) => document.getElementById(id);
const statusEl = $("status");

function setStatus(message) {
  statusEl.textContent = message;
}

function fahrenheit(celsius) {
  return (celsius * 9) / 5 + 32;
}

function cozyScore(current) {
  let score = 100;
  score -= Math.min(Math.abs(fahrenheit(current.apparent_temperature) - 70) * 1.25, 32);
  score -= Math.min((current.precipitation ?? 0) * 12, 30);
  score -= Math.min((current.wind_speed_10m ?? 0) * 1.25, 25);
  return Math.max(0, Math.round(score));
}

function formatPlace(result) {
  return [result.name, result.admin1, result.country].filter(Boolean).join(", ");
}

async function fetchJson(url, params) {
  const response = await fetch(`${url}?${new URLSearchParams(params)}`);
  if (!response.ok) {
    throw new Error(`Weather service returned ${response.status}`);
  }
  return response.json();
}

async function geocodeCity(city) {
  const payload = await fetchJson(GEOCODING_URL, {
    name: city,
    count: 1,
    language: "en",
    format: "json"
  });
  if (!payload.results?.length) {
    throw new Error(`I could not find ${city}. Try Pullman, San Juan, or Bogotá.`);
  }
  const [result] = payload.results;
  return { name: formatPlace(result), latitude: result.latitude, longitude: result.longitude };
}

async function fetchWeather(place) {
  const payload = await fetchJson(FORECAST_URL, {
    latitude: place.latitude,
    longitude: place.longitude,
    current: "temperature_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
    temperature_unit: "celsius",
    wind_speed_unit: "mph",
    precipitation_unit: "inch",
    timezone: "auto"
  });
  return { place: place.name, current: payload.current, live: true };
}

function demoWeather() {
  return {
    place: PULLMAN.name,
    live: false,
    current: {
      temperature_2m: 21,
      apparent_temperature: 20.5,
      precipitation: 0,
      weather_code: 2,
      wind_speed_10m: 5.6,
      time: "2026-02-14T18:30"
    }
  };
}

function renderForecast(weather) {
  const current = weather.current;
  const condition = weatherCodes[current.weather_code] ?? { text: "mysterious weather", icon: "✨", mood: "clear" };
  const words = copy[condition.mood];
  const temp = Math.round(fahrenheit(current.temperature_2m));
  const feels = Math.round(fahrenheit(current.apparent_temperature));
  const score = cozyScore(current);

  $("forecast-card").classList.remove("hidden");
  $("love-card").classList.remove("hidden");
  $("ritual-card").classList.remove("hidden");
  $("place").textContent = weather.place;
  $("updated").textContent = weather.live ? "Live weather" : "Preview mode";
  $("temperature").textContent = `${temp}°F`;
  $("weather-orb").textContent = condition.icon;
  $("condition").textContent = condition.text;
  $("feels-like").textContent = `${feels}°F`;
  $("rain").textContent = `${Number(current.precipitation ?? 0).toFixed(2)} in`;
  $("wind").textContent = `${Math.round(current.wind_speed_10m)} mph`;
  $("cozy").textContent = `${score}/100`;
  $("love-title").textContent = words.title;
  $("love-note").textContent = words.note;
  $("greenhouse-tip").textContent = words.greenhouse;
  $("caribbean-tip").textContent = words.caribbean;
  $("date-seed").textContent = words.date;
  setStatus(weather.live ? "Weather is working. This is her live forecast." : "Preview loaded. Live weather is one tap away.");
}

async function loadPlace(place) {
  setStatus("Reading the sky for her...");
  try {
    renderForecast(await fetchWeather(place));
  } catch (error) {
    console.error(error);
    renderForecast(demoWeather());
    setStatus(`Live weather could not load, so I showed the Pullman preview. ${error.message}`);
  }
}

$("demo-weather").addEventListener("click", () => renderForecast(demoWeather()));

$("use-location").addEventListener("click", () => {
  if (!navigator.geolocation) {
    setStatus("This browser does not support location. Try typing her city instead.");
    return;
  }

  setStatus("Asking the iPhone for her location...");
  navigator.geolocation.getCurrentPosition(
    (position) => loadPlace({
      name: "Her current sky",
      latitude: position.coords.latitude,
      longitude: position.coords.longitude
    }),
    () => setStatus("Location was not shared. Type a city or preview Pullman."),
    { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 }
  );
});

$("city-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const city = new FormData(event.currentTarget).get("city")?.toString().trim();
  if (!city) {
    setStatus("Type a city first, mi amor.");
    return;
  }

  setStatus(`Finding ${city}...`);
  try {
    await loadPlace(await geocodeCity(city));
  } catch (error) {
    console.error(error);
    setStatus(error.message);
  }
});

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("service-worker.js").catch((error) => {
      console.warn("Service worker registration failed", error);
    });
  });
}

renderForecast(demoWeather());
