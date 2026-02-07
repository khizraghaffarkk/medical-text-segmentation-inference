import nibabel as nib
import matplotlib.pyplot as plt

# Load images
#img_data = nib.load("./input/case001.nii.gz").get_fdata()
#seg_data = nib.load("./output_folder/case001.nii.gz").get_fdata()

img_data = nib.load("./input/case001.nii.gz").get_fdata()
seg_data = nib.load("./output_folder/case001_stomach.nii.gz").get_fdata()

# Pick a slice (middle slice)
slice_idx = img_data.shape[2] // 2

plt.figure(figsize=(10,5))
plt.subplot(1,2,1)
plt.imshow(img_data[:,:,slice_idx], cmap='gray')
plt.title('Original Scan')
plt.axis('off')

plt.subplot(1,2,2)
plt.imshow(img_data[:,:,slice_idx], cmap='gray')
plt.imshow(seg_data[:,:,slice_idx], cmap='Reds', alpha=0.5)
plt.title('Scan + Segmentation')
plt.axis('off')

plt.show()
