# Black–Scholes Pricing to Implied Volatility Inversion Pipeline

An institutional-grade quantitative framework designed to extract implied volatility structures from European option premiums. The project utilizes an optimized numerical **Newton-Raphson inversion algorithm** to map out underlying volatility skews across multidimensional strike matrices and maturity grids.

---

## Project Objective

Standard Black-Scholes dynamics assume flat constant volatility across all strike profiles—a theory fundamentally contradicted by actual market dynamics. This pipeline bridges that structural gap by:
* Instantiating analytical Black-Scholes European pricing mechanics.
* Formulating exact, dynamically calculated local partial derivatives (**Vega**) to stabilize numerical optimization loops.
* Generating systematic grid matrices to isolate and study asymmetric market-driven **Volatility Skew / Smiles**.

---

## Quantitative Architecture & Methodology

### 1. Mathematical Core
The pipeline implements the analytical Black-Scholes formula for European options, where the call price $C$ is modeled as:

$$C = S_0 N(d_1) - K e^{-rT} N(d_2)$$

Where:
* $d_1 = \frac{\ln(S_0/K) + (r + \sigma^2/2)T}{\sigma \sqrt{T}}$
* $d_2 = d_1 - \sigma \sqrt{T}$

### 2. Numerical Inversion via Newton-Raphson
Because the Black-Scholes equation cannot be rearranged analytically to isolate volatility ($\sigma$), the framework solves for roots numerically. Using the objective functions:

$$f(\sigma) = C_{\text{Theoretical}}(\sigma) - C_{\text{Market}} = 0$$

The iteration updates step-wise using analytical **Vega** as the localized directional derivative:

$$\sigma_{n+1} = \sigma_n - \frac{f(\sigma_n)}{\text{Vega}(\sigma_n)}$$

$$\text{Vega} = \frac{\partial C}{\partial \sigma} = S_0 \sqrt{T} N'(d_1)$$

> **Stabilization Layer:** Standard Newton-Raphson calculations often break down or oscillate heavily when evaluating deep Out-Of-The-Money (OTM) or In-The-Money (ITM) strikes due to vanishing Vega gradients ($\text{Vega} \to 0$). This engine integrates dynamic numerical fallbacks, bounding limits, and heuristic initial approximations to ensure a 100% convergence yield across shifting regimes.

---

## Execution and Output

The pipeline constructs a multi-asset grid tracking historical market matrices. Running the script extracts the implied volatility smile from multi-period expiries.

