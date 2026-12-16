import { useEffect, useState } from "react";
import { api, getApiError } from "../lib/api";
import { ErrorText } from "./UI";
import { TranslateTree } from "./TranslateTree";

interface LocationCountry {
  name: string;
  regions: string[];
}

interface Props {
  country: string;
  region: string;
  onChange: (country: string, region: string) => void;
}

export function SocialLocationFields({ country, region, onChange }: Props) {
  const [locations, setLocations] = useState<LocationCountry[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    api.get<{ countries: LocationCountry[] }>("/social/locations")
      .then((response) => {
        if (active) setLocations(response.data.countries);
      })
      .catch((cause) => {
        if (active) setError(getApiError(cause));
      });
    return () => { active = false; };
  }, []);

  const selectedCountry = locations.find((item) => item.name === country);
  return <TranslateTree><div className="social-location-fields">
    <label className="field"><span>País</span>
      <select value={country} required disabled={!locations.length} onChange={(event) => onChange(event.target.value, "")}>
        <option value="">{error ? "No se pudo cargar el catálogo" : "Selecciona un país"}</option>
        {locations.map((item) => <option key={item.name} value={item.name}>{item.name}</option>)}
      </select>
    </label>
    <label className="field"><span>Región / Estado</span>
      <select value={region} required disabled={!selectedCountry} onChange={(event) => onChange(country, event.target.value)}>
        <option value="">{selectedCountry ? "Selecciona una región o estado" : "Primero selecciona un país"}</option>
        {selectedCountry?.regions.map((item) => <option key={item} value={item}>{item}</option>)}
      </select>
    </label>
    {error && <ErrorText>{error}</ErrorText>}
  </div></TranslateTree>;
}
