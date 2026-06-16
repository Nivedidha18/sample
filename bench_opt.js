const { performance } = require('perf_hooks');

const G = 9.81;
const TWO_NINTHS_G = (2 / 9) * G;
const FOUR_THIRDS_PI = (4 / 3) * Math.PI;
const INV_FOUR_THIRDS_PI = 1 / FOUR_THIRDS_PI;
const RHO_AIR_CONST = 287 * 293.15;

function runPhysicsSimulation(inputs) {
  const { rho_slurry, Rinit, Pdegas, gamma, mu, VesselUsed, MixLiters } =
    inputs;
  let VD = VesselUsed === 50 ? 0.45 : VesselUsed === 100 ? 0.5 : 0.648;
  const t0 = performance.now();
  const vol_m3 = MixLiters * 0.001,
    area = Math.PI * (VD * VD * 0.25);
  let h = vol_m3 / area;
  const Vinit = FOUR_THIRDS_PI * (Rinit * Rinit * Rinit);
  const Pinit = 101325 + (rho_slurry * G * h);
  const C = Pinit * Vinit;
  const C_over_FOUR_THIRDS_PI = C * INV_FOUR_THIRDS_PI;
  const two_gamma = 2 * gamma;
  const two_gamma_over_rho = two_gamma / rho_slurry;

  let Pfar = Pdegas + (rho_slurry * G * h);
  const nu = mu / rho_slurry;
  const four_nu = 4 * nu;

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
    const R_c2 = R_c * R_c;
    const num = Pfar_c * R_c - C / (FOUR_THIRDS_PI * R_c2);
    const dd =
      -(1 / R_c2) *
      (1.5 * R_c * R_dot_c * R_dot_c +
        four_nu * R_dot_c +
        two_gamma_over_rho +
        num / rho_slurry);
    return [dRdt, dd];
  }

  function step(R_c, R_dot_c, dt, Pfar_c) {
    const k1 = deriv(R_c, R_dot_c, Pfar_c);
    const dt05 = 0.5 * dt;
    const k2 = deriv(
      R_c + dt05 * k1[0],
      R_dot_c + dt05 * k1[1],
      Pfar_c
    );
    const k3 = deriv(
      R_c + dt05 * k2[0],
      R_dot_c + dt05 * k2[1],
      Pfar_c
    );
    const k4 = deriv(R_c + dt * k3[0], R_dot_c + dt * k3[1], Pfar_c);
    const dt_sixth = dt / 6;
    const nR = R_c + dt_sixth * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]);
    const nRd =
      R_dot_c + dt_sixth * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]);
    return nR < 1e-9 ? [1e-9, 0] : [nR, nRd];
  }

  for (let i = 0; i < N; i++) {
    if (i < 100) {
      time_step = 0.0001;
      const r = step(R, R_dot, time_step, Pfar);
      R = r[0];
      R_dot = r[1];
    } else {
      time_step = 0.5;
      let Re = R;
      for (let k = 0; k < 20; k++) {
        const Pg = Pfar + two_gamma / Re;
        Re = Math.cbrt(C_over_FOUR_THIRDS_PI / Pg);
      }
      R = Re;
      R_dot = 0;
    }
    t += time_step;
    const R2 = R * R;
    const Vn = FOUR_THIRDS_PI * R2 * R;
    const Pn = (P * V) / Vn;
    const rho_air = Pn / RHO_AIR_CONST;
    const v = (TWO_NINTHS_G * R2 * (rho_air - rho_slurry)) / mu;
    h += v * time_step;
    if (h <= 0) {
      total_time = t;
      final_radius = R;
      break;
    }
    const Pgravity = rho_slurry * G * h;
    Pfar = Pdegas + Pgravity;
    total_time = t;
    final_radius = R;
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
