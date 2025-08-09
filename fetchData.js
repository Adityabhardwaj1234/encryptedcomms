async function fetchData(startLine = 0) {
  try {
    const response = await fetch(`http://127.0.0.1:5050/data?start=${startLine}`, {
      headers: { "X-API-KEY": API_KEY }
    });
    const jsonData = await response.json();
    console.log(jsonData);
  } catch (e) {
    console.error(e);
  }
}

// Example: Fetch logs from line 50 onwards
fetchData(50);
