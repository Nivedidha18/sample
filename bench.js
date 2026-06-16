const { performance } = require('perf_hooks');

const G = 9.81;
function runPhysicsSimulation(inputs) {
  const { rho_slurry, Rinit, Pdegas, gamma, mu, VesselUsed, MixLiters } =
    inputs;
  let VD = VesselUsed === 50 ? 0.45 : VesselUsed === 100 ? 0.5 : 0.648;
  const t0 = performance.now();
  const vol_m3 = MixLiters * 0.001,
    area = Math.PI * Math.pow(VD / 2, 2);
  let h = vol_m3 / area;
  const Vinit = (4 / 3) * Math.PI * Math.pow(Rinit, 3);
  let Pgravity = rho_slurry * G * h,
    Pinit = 101325 + Pgravity,
    Pfar = Pdegas + Pgravity;
  const nu = mu / rho_slurry;
  let R = Rinit,
    R_dot = 0,
    V = Vinit,
    P = Pinit,
    t = 0,
    time_step = 0.0001;
  const N = 50000;
  let final_radius = R,
    total_time = 0;
  const trajectory = [];

  function deriv(R_c, R_dot_c, Pfar_c) {
    if (R_c <= 1e-9) return [0, 0];
    const dRdt = R_dot_c;
    const num =
      Pfar_c * R_c -
      (Pinit * Vinit) / ((4 / 3) * Math.PI * Math.pow(R_c, 2));
    const dd =
      -(1 / Math.pow(R_c, 2)) *
      (1.5 * R_c * Math.pow(R_dot_c, 2) +
        4 * nu * R_dot_c +
        (2 * gamma) / rho_slurry +
        num / rho_slurry);
    return [dRdt, dd];
  }
  function step(R_c, R_dot_c, dt, Pfar_c) {
    const k1 = deriv(R_c, R_dot_c, Pfar_c);
    const k2 = deriv(
      R_c + 0.5 * dt * k1[0],
      R_dot_c + 0.5 * dt * k1[1],
      Pfar_c
    );
    const k3 = deriv(
      R_c + 0.5 * dt * k2[0],
      R_dot_c + 0.5 * dt * k2[1],
      Pfar_c
    );
    const k4 = deriv(R_c + dt * k3[0], R_dot_c + dt * k3[1], Pfar_c);
    const nR = R_c + (dt / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]);
    const nRd =
      R_dot_c + (dt / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]);
    return nR < 1e-9 ? [1e-9, 0] : [nR, nRd];
  }
  for (let i = 0; i < N; i++) {
    t += time_step;
    if (i < 100) {
      time_step = 0.0001;
      const r = step(R, R_dot, time_step, Pfar);
      R = r[0];
      R_dot = r[1];
    } else {
      time_step = 0.5;
      const C = Pinit * Vinit;
      let Re = R;
      for (let k = 0; k < 20; k++) {
        const Pg = Pfar + (2 * gamma) / Re;
        const Ve = C / Pg;
        Re = Math.pow(Ve / ((4 / 3) * Math.PI), 1 / 3);
      }
      R = Re;
      R_dot = 0;
    }
    const Vn = (4 / 3) * Math.PI * Math.pow(R, 3);
    const Pn = (P * V) / Vn;
    const rho_air = Pn / (287 * 293.15);
    const v =
      ((2 / 9) * G * Math.pow(R, 2) * (rho_air - rho_slurry)) / mu;
    h += v * time_step;
    Pgravity = rho_slurry * G * h;
    Pfar = Pdegas + Pgravity;
    total_time = t;
    final_radius = R;
    if (h <= 0) break;
    V = Vn;
    P = Pn;
    if (i % 20 === 0)
      trajectory.push({ t: total_time, R: R * 1e6, h: h * 100, P: Pn });
  }
  return performance.now() - t0;
}

const inputs = {
  rho_slurry: 2200,
  Rinit: 350 * 1e-6,
  Pdegas: 5000,
  gamma: 0.041,
  mu: 23.42,
  VesselUsed: 50,
  MixLiters: 50
};

// Warmup
for(let i=0; i<10; i++) runPhysicsSimulation(inputs);

let total = 0;
const iters = 50;
for(let i=0; i<iters; i++) {
  total += runPhysicsSimulation(inputs);
}
console.log(`Average execution time: ${(total / iters).toFixed(4)} ms`);
