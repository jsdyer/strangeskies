// CADORS identifies the aerodrome with its ICAO code. Terminal Pulse uses IATA.
const airports = new Map([
  ["CYVR", "YVR"], ["CYHZ", "YHZ"], ["CYYZ", "YYZ"], ["CYUL", "YUL"],
  ["CYOW", "YOW"], ["CYWG", "YWG"], ["CYEG", "YEG"], ["CYYC", "YYC"],
]);

export function airportCode(aerodrome) {
  return airports.get(aerodrome);
}

export function annualMovements(dataset, iata, year) {
  if (dataset?.schema_version !== 1 || dataset.measure !== "Annual passenger movements") return null;
  const value = dataset.airports?.[iata]?.years?.[year];
  return Number.isSafeInteger(value) && value >= 0 ? value : null;
}

let trafficRequest;
export function loadTraffic() {
  if (!trafficRequest) {
    trafficRequest = fetch("/terminalpulse/airport-years.json").then(response => {
      if (!response.ok) throw new Error("Airport history unavailable");
      return response.json();
    }).catch(error => {
      trafficRequest = null;
      throw error;
    });
  }
  return trafficRequest;
}
