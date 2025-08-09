const API_KEY = "YourClientApiKeyHere"; // Must match server's API key

async function sendData(payload) {
  try {
    const response = await fetch("http://127.0.0.1:5050/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-KEY": API_KEY
      },
      body: JSON.stringify(payload)
    });
    console.log(await response.json());
  } catch (e) {
    console.error(e);
  }
}

sendData("Hello!");


fetch("http://127.0.0.1:5050/data?start=50", {
  headers: { "X-API-KEY": API_KEY }
});
