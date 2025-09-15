import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(-2, 2, 1000)
y = -(x**2 - 1)**2

plt.figure(figsize=(10, 6))
plt.plot(x, y, 'b-', linewidth=2)
plt.axhline(y=0, color='k', linestyle='--', alpha=0.3)
plt.axvline(x=-1, color='r', linestyle=':', alpha=0.7, label='x = -1')
plt.axvline(x=1, color='r', linestyle=':', alpha=0.7, label='x = 1')
plt.xlabel('x')
plt.ylabel('f(x)')
plt.title('反例: f(x) = -(x² - 1)² (严格拟凹但有两个最大点)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()