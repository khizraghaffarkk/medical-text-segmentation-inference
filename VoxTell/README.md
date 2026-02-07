# VoxTell (napari-voxtell) Installation & Usage Guide (Windows)

This guide explains how to install and run **VoxTell** on **Windows**, with two options:

**Option A:** Automatic installation using a PowerShell script  
**Option B:** Manual installation step-by-step (no script)

### Quick Start (Download from This Repository)

If you have downloaded the following files from this repository:

-   `cli_inference_visualize.py`
-   `cli_slices_inference_visualize.py`
-   `install_voxtell.ps1`
-   `README.md`


The script will automatically move these files into the cloned napari-voxtell folder, so you don’t need to do it manually.
Then you can start Voxtell immediately by running the PowerShell script (Option A).

## Project Structure

After downloading all files from this repository, your folder should look like this:
```plaintext
Your_Project_Folder/
├── cli_inference_visualize.py # script to visualize CLI outputs
├── cli_slices_inference_visualize.py # interactive slice viewer
├── install_voxtell.ps1 # PowerShell installation script
├── README.md # README file
```

VoxTell can be used in two ways:

-   **Napari GUI Plugin** (interactive segmentation)
-   **Command Line Inference** (batch segmentation with multiple prompts)

### Requirements
Before starting, make sure you have:

#### System & Software Requirements

-   Windows 10 / Windows 11
-   NVIDIA GPU, Git
-   CUDA driver installed
-   At least **20GB RAM**
-   Miniconda / Anaconda
-   install_voxtell.ps1 (available in this repository)
     
----------
## Option A: Install & Run VoxTell using PowerShell Script 

This method automatically:

-   Creates a conda environment
-   Installs PyTorch CUDA wheels
-   Clones napari-voxtell repo
-   Installs the plugin
-   Optionally downloads model weights
-   Optionally launches Napari
-   Optionally runs CLI inference

----------
### 1.  Save Script

Download the PowerShell script from this repository:
📄 `install_voxtell.ps1`

### 2. Run Script

Open **PowerShell** inside the folder where the script is saved & Run (it may take some time)::
```bash
Set-ExecutionPolicy  -Scope  Process  -ExecutionPolicy Bypass
.\install_voxtell.ps1
```

After the script completes, you can launch **Napari** and perform segmentation.

----------

### 3. After Installation (How to run later)

Whenever you want to use VoxTell again:
```bash
conda activate voxtell
napari -w napari-voxtell
```
## Option B: Manual Installation Step-by-Step (No Script)

This method is useful if you want full control and understand each step.

----------

### 1. Open PowerShell

Go to your working folder, for example:
```bash
cd C:\Users\<USER_NAME>\Documents\Project 
```
----------

### 2. Create Conda Environment
```bash
conda create -n voxtell python=3.12  -y
``` 
Activate it:
```bash
conda activate voxtell
```
----------

### 3. Install PyTorch CUDA 12.8

Upgrade pip first:
```bash
python -m pip install --upgrade pip 
```
Then install CUDA wheels (choose the correct CUDA wheel version based on your GPU compatibility):
```bash
pip install torch==2.8.0 torchvision==0.23.0  --index-url https://download.pytorch.org/whl/cu128
```
----------

### 4. Clone napari-voxtell Repository
```bash
git clone https://github.com/MIC-DKFZ/napari-voxtell  cd napari-voxtell
```
----------

### 5. Install napari-voxtell Plugin
```bash
pip install -e .
```
----------

### 6. Launch Napari VoxTell Plugin

Run:
```bash
napari -w napari-voxtell
```
Napari should open and load VoxTell plugin.

## Download VoxTell Model Weights (Required for CLI inference)

If you only use Napari GUI, model weights are automatically downloaded from Hugging Face on first use.

But for **command line inference**, you should download the model weights manually.

----------

### 1. Install huggingface_hub
```bash
pip install huggingface_hub
```
----------

## 2. Download weights into folder `voxtell_models`

Run:
```bash
python -c "
from huggingface_hub import snapshot_download

MODEL_NAME = 'voxtell_v1.1'
DOWNLOAD_DIR = r'./voxtell_models'

snapshot_download(
    repo_id='mrokuss/VoxTell',
    allow_patterns=[f'{MODEL_NAME}/*', '*.json'],
    local_dir=DOWNLOAD_DIR
)

print('Download complete.')
"
```
After download, the model will be located at:
`voxtell_models/voxtell_v1.1/` 

----------

## CLI Inference Example (Multiple Prompts)

Once weights are downloaded, you can run segmentation from terminal. With VoxTell, you can perform **multi-prompt segmentation**. However, this feature is currently **only supported through the command-line (CLI) inference** (with a limitation) and is **not available in the Napari VoxTell plugin**.

Example:

**NOTE:** Place the input image you want to segment into the input/ folder before running these commands.
**Single prompt:**
```bash
voxtell-predict -i ./input/case001.nii.gz -o output_folder -m ./voxtell_models/voxtell_v1.1 -p "liver"
# Output: output_folder/case001_liver.nii.gz
```
**Multiple prompts (saves individual files by default):**
```bash
voxtell-predict -i ./input/case001.nii.gz -o output_folder -m ./voxtell_models/voxtell_v1.1 -p "liver" "spleen" "right kidney"
# Outputs: 
#   output_folder/case001_liver.nii.gz
#   output_folder/case001_spleen.nii.gz
#   output_folder/case001_right_kidney.nii.gz
```
**Save combined multi-label file:**
```bash
voxtell-predict -i ./input/case001.nii.gz -o output_folder -m ./voxtell_models/voxtell_v1.1 -p "liver" "spleen" "right kidney" --save-combined
# Output: output_folder/case001.nii.gz (multi-label: 1=liver, 2=spleen, 3=right kidney)
# ⚠️ WARNING: Overlapping structures will be overwritten by later prompts (limitation)
```

### Visualize CLI Segmentation Results

After running CLI inference, you can visualize the segmentation results using the custom scripts  (available in this repository):

1.  **`cli_inference_visualize.py`**
    -   Loads the original CT scan and the predicted segmentation mask.
    -   Displays the overlay of segmentation on the original scan.
        
2.  **`cli_slices_inference_visualize.py`**
    -   Interactive version using **matplotlib slider**.
    -   Allows you to **scroll through different slices** of both the original scan and the segmentation overlay.
   
### Run the Visualization Scripts
```bash
python cli_inference_visualize.py
python cli_slices_inference_visualize.py
```

----------
## Running VoxTell Later 
If you want to use VoxTell again:
```bash
conda activate voxtell
cd napari-voxtell 
napari -w napari-voxtell
```

## Remove Environment

If you want to remove the conda environment after use:
```bash
conda deactivate
conda env remove -n voxtell
```

----------

## Notes

-   **Napari GUI** is best for interactive segmentation and visualization.
-   **CLI inference** is best for batch segmentation using multiple prompts.
-   Downloading weights is mandatory if you want CLI inference.
-   VRAM Usage Note: Text prompt segmentation typically uses ~9586 MiB ≈ 9.36 GB to 17.6 GB of GPU memory depending on image size and number of prompts.
  
