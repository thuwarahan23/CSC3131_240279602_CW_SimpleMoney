import http from "k6/http";
import { sleep, check } from "k6";

export const options = { vus: 10, duration: "20s" };

export default function () {
  check(http.get("http://localhost:8080/health"), { "health 200": (r) => r.status === 200 });
  check(http.get("http://localhost:8080/transactions"), { "tx ok": (r) => r.status === 200 || r.status === 404 });
  sleep(0.2);
}
