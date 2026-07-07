import numpy as np
from scipy.stats import norm

class BlackScholesEngine:
    @staticmethod
    def price_european_option(S: float, K: float, T: float, r: float, sigma: float, option_type: str = 'call') -> float:
        """
        Calculates the theoretical Black-Scholes price for a European option.
        """
        if T <= 0:
            return max(0.0, S - K) if option_type == 'call' else max(0.0, K - S)
        
        d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
        d2 = d1 - sigma * np.sqrt(T)
        
        if option_type.lower() == 'call':
            return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
        elif option_type.lower() == 'put':
            return K * np.exp(-r * T) * norm.white_cdf(-d2) - S * norm.cdf(-d1)
        else:
            raise ValueError("option_type must be 'call' or 'put'")

    @staticmethod
    def calculate_vega(S: float, K: float, T: float, r: float, sigma: float) -> float:
        """
        Calculates the analytical Vega (partial derivative with respect to volatility).
        """
        if T <= 0 or sigma <= 0:
            return 0.0
        d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
        return S * np.sqrt(T) * norm.pdf(d1)


class VolatilityInverter:
    @staticmethod
    def newton_raphson(market_price: float, S: float, K: float, T: float, r: float, 
                       option_type: str = 'call', max_iter: int = 100, tol: float = 1e-6) -> float:
        """
        Inverts the Black-Scholes formula using Newton-Raphson to find Implied Volatility.
        """
        # Define intrinsic floor value
        intrinsic_value = max(0.0, S - K) if option_type == 'call' else max(0.0, K - S)
        if market_price <= intrinsic_value:
            return 0.0

        # Initial guess (Brenner and Subrahmanyam 1988 approximation or flat 20%)
        sigma = np.sqrt(2 * np.pi / T) * (market_price / S) if S == K else 0.20
        
        for _ in range(max_iter):
            price = BlackScholesEngine.price_european_option(S, K, T, r, sigma, option_type)
            vega = BlackScholesEngine.calculate_vega(S, K, T, r, sigma)
            
            # Avoid division by zero/extremely small Vega near deep ITM/OTM barriers
            if abs(vega) < 1e-8:
                # Fallback to a small nudge step
                sigma += 0.05
                continue
                
            diff = price - market_price
            
            if abs(diff) < tol:
                return sigma
                
            # Update step
            sigma_new = sigma - diff / vega
            
            # Prevent negative volatility jumps
            if sigma_new <= 0:
                sigma_new = sigma / 2
                
            sigma = sigma_new

        return np.nan # Return NaN if it fails to converge
