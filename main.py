import numpy as np
import matplotlib.pyplot as plt
from src.engine import BlackScholesEngine, VolatilityInverter

def generate_mock_market_data(S, strikes, maturities, r):
    """
    Simulates market prices embedded with an artificial negative skew 
    (higher IV for lower strikes).
    """
    market_grid = {}
    for T in maturities:
        market_grid[T] = {}
        for K in strikes:
            # Generate a structural skew: IV ranges from 35% (low strike) to 15% (high strike)
            true_skew_iv = 0.25 - 0.001 * (K - S) + 0.02 * (T)
            true_skew_iv = max(0.05, true_skew_iv) # bound floor
            
            mkt_price = BlackScholesEngine.price_european_option(S, K, T, r, true_skew_iv, 'call')
            market_grid[T][K] = mkt_price
    return market_grid

def main():
    # Market Environment
    S = 100.0       # Current Spot Price
    r = 0.05        # Risk-free rate (5%)
    
    strikes = np.linspace(85, 115, 15)      # Strike Matrix Bounds
    maturities = [0.1, 0.25, 0.5, 1.0]     # Expirations (1m, 3m, 6m, 1y)

    print(">> Generating synthetic market option prices embedded with skew...")
    market_prices = generate_mock_market_data(S, strikes, maturities, r)
    
    # Grid Matrix Execution
    print(">> Running Newton-Raphson Implied Volatility Inversion Pipeline...")
    plt.figure(figsize=(10, 6))
    
    for T in maturities:
        iv_curve = []
        for K in strikes:
            mkt_p = market_prices[T][K]
            # Invert out the Implied Volatility
            iv = VolatilityInverter.newton_raphson(mkt_p, S, K, T, r, option_type='call')
            iv_curve.append(iv)
            
        plt.plot(strikes, np.array(iv_curve) * 100, marker='o', label=f'T = {T} Years')
        
    # Formatting the Volatility Skew Plot
    plt.title("Extracted Implied Volatility Surface Skew via Newton-Raphson", fontsize=12, fontweight='bold')
    plt.xlabel("Strike Price (K)", fontsize=10)
    plt.ylabel("Implied Volatility (%)", fontsize=10)
    plt.axvline(x=S, color='red', linestyle='--', alpha=0.7, label='Spot Price (ATM)')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend()
    
    print(">> Pipeline finished execution successfully. Displaying Skew Curve Map.")
    plt.show()

if __name__ == "__main__":
    main()