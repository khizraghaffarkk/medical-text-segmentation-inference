import nibabel as nib
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# Load images
img_data = nib.load("./input/case001.nii.gz").get_fdata()
seg_data = nib.load("./output_folder/case001_liver.nii.gz").get_fdata()

# Initial slice
slice_idx = img_data.shape[2] // 2

# Create figure
fig, ax = plt.subplots(1, 2, figsize=(12, 6))
plt.subplots_adjust(bottom=0.15)

# Show initial slice
img_ax = ax[0].imshow(img_data[:, :, slice_idx], cmap='gray')
ax[0].set_title("Original Scan")
ax[0].axis('off')

# For overlay, show both scan and segmentation
scan_ax = ax[1].imshow(img_data[:, :, slice_idx], cmap='gray')
overlay = ax[1].imshow(seg_data[:, :, slice_idx], cmap='Reds', alpha=0.5)
ax[1].set_title("Scan + Segmentation")
ax[1].axis('off')

# Slider
axslice = plt.axes([0.2, 0.05, 0.6, 0.03])
slider = Slider(axslice, 'Slice', 0, img_data.shape[2]-1, valinit=slice_idx, valstep=1)

# Update function
def update(val):
    idx = int(slider.val)
    img_ax.set_data(img_data[:, :, idx])
    scan_ax.set_data(img_data[:, :, idx])
    overlay.set_data(seg_data[:, :, idx])
    fig.canvas.draw_idle()

slider.on_changed(update)

plt.show()
