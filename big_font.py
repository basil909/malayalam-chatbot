import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay
import numpy as np

# Example confusion matrix data
cm = np.array([[2, 0, 0],
               [0, 877, 3],
               [0, 0, 28]])

# Define labels for the confusion matrix
labels = ["location", "no_entity", "text_to_translate"]

# Plot the confusion matrix
plt.figure(figsize=(10, 8))  # Adjust figure size
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
disp.plot(cmap="Blues", ax=plt.gca(), colorbar=True)

# Customize font sizes
plt.title("Entity Confusion Matrix", fontsize=20)  # Title font size
plt.xlabel("Predicted Label", fontsize=16)         # X-axis label font size
plt.ylabel("True Label", fontsize=16)             # Y-axis label font size
plt.xticks(fontsize=14)                           # X-axis tick font size
plt.yticks(fontsize=14)                           # Y-axis tick font size

# Customize colorbar ticks to remove scientific notation
colorbar = disp.im_.colorbar
colorbar.formatter.set_powerlimits((0, 0))  # Disable scientific notation
colorbar.update_ticks()  # Apply the formatting changes
colorbar.ax.tick_params(labelsize=14)  # Adjust colorbar font size

plt.tight_layout()  # Adjust layout to prevent clipping
plt.show()