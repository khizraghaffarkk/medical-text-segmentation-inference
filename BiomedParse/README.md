# BiomedParse v2 Installation & Usage Guide (Windows)

This guide explains how to install and run **BiomedParse v2** on **Windows**, using a GPU-enabled Docker container.

You can install BiomedParse in two ways:

**Option A:** Automatic installation using a PowerShell script  
**Option B:** Manual installation step-by-step (no script)

### Quick Start (Download from This Repository)

If you have downloaded the following files from this repository:

-   `Dockerfile.gpu`
-   `web_ui.py`
-   `install_biomedparseV2.ps1`

The script will automatically move these files into the cloned BiomedParse folder, so you don’t need to do it manually.
Then you can start BiomedParse immediately by running the PowerShell script (Option A). No need to clone the Microsoft repo manually.

## Project Structure

After downloading all files from this repository, your folder should look like this:
```plaintext
Your_Project_Folder/
├── Dockerfile.gpu            # Dockerfile for building GPU-enabled container
├── web_ui.py                 # Python script to launch the Web UI
├── install_biomedparseV2.ps1 # PowerShell installation & launcher script
├── model_weights/            # Folder to store the model checkpoint 
├── biomedparse_v2.ckpt       # Downloaded BiomedParse model checkpoint
├── README.md                 # This README file
```

#### Notes:
-   `model_weights/` will be **created automatically** by the script if it doesn’t exist.
-   `biomedparse_v2.ckpt` is downloaded from Hugging Face into `model_weights/`.
-   `Dockerfile.gpu` and `web_ui.py` must be in the **same folder** as `install_biomedparseV2.ps1`.
-   All commands in the script assume this folder structure.

----------

### Requirements

Before starting, make sure you have:

#### System & Software Requirements

-  Windows 10 / Windows 11
-  Git, NVIDIA GPU
-  CUDA driver installed
-  At least **8 GB RAM** (more recommended for large images)
-  Miniconda / Anaconda
-  Docker Desktop 
-  Dockerfile.gpu (available in this repository)
-  Web_ui.py (available in this repository)
-  install_biomedparseV2.ps1 (available in this repository)
    

📌 **Important:** Make sure **Docker Engine / Docker Desktop is running** before launching BiomedParse.

----------

## Option A: Install & Run BiomedParse using PowerShell Script

This method automatically:

-   Clones the BiomedParse repository
-   Creates a conda environment (`biomedparse_v2`)
-   Installs `huggingface_hub`
-   Builds the Docker GPU image
-   Downloads the BiomedParse model checkpoint (`.ckpt`)
-   Launches BiomedParse Web UI in Docker
    
----------

### 1. Save Script

Download the PowerShell script from this repository:
📄 `install_biomedparseV2.ps1`

----------

### 2. Run Script

Open **PowerShell** inside the folder where the script is saved and run (It will take some time):
```bash
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\install_biomedparse.ps1
```
### 3. Open Web UI

After the container starts, open your browser:

👉 [http://localhost:7861](http://localhost:7861)

You should now see the **BiomedParse Web Interface**.
**Quick test:** Sample images (npz format) are available in the example/imgs folder inside biomedparse repository for testing.

----------

### After Installation (How to run later)

Whenever you want to run BiomedParse again:
```bash
conda activate biomedparse_v2 
cd BiomedParse
```
Then launch Docker manually (same command used inside the script) or re-run the script.

----------

## Option B: Manual Installation Step-by-Step (No Script)

This method is useful if you want full control and understand each step.

----------

### 1. Open PowerShell

Go to your working folder, for example:
```bash
cd C:\Users\<USER_NAME>\Documents\Project
```

----------

### 2. Clone BiomedParse Repository
```bash
git clone https://github.com/microsoft/BiomedParse.git 
cd BiomedParse
```
----------

### 3. Create Conda Environment

```bash
conda create -n biomedparse_v2 python=3.10.14 -y
```

Activate it:

```bash
conda activate biomedparse_v2
```
----------

### 4. Install Required Python Packages

Upgrade pip:

```bash
python -m pip install --upgrade pip
```
Install Hugging Face Hub (used to download model weights):

```bash
pip install huggingface_hub
```

----------

## Download BiomedParse Model Weights

BiomedParse requires the checkpoint file:

📌 `biomedparse_v2.ckpt`

----------

### 1. Create model folder

Inside the `BiomedParse` folder, create:
```bash
mkdir model_weights
```
----------

### 2. Download the checkpoint into `model_weights`

Run:
```bash
python -c "
from huggingface_hub import hf_hub_download

ckpt = hf_hub_download(
    repo_id='microsoft/BiomedParse',
    filename='biomedparse_v2.ckpt',
    local_dir='model_weights',
    local_dir_use_symlinks=False
)

print('Downloaded checkpoint:', ckpt)
"
```

After download, the checkpoint will be located at:

`BiomedParse/model_weights/biomedparse_v2.ckpt` 

📌 **Note:** If download fails, login first:

```bash
huggingface-cli login
```

----------

## Build Docker Image (GPU Version)

Make sure Docker Desktop is running.
Inside the BiomedParse folder, build the Docker GPU image:
-   `Dockerfile.gpu` **must exist** inside `BiomedParse` before you build the Docker image.
```bash
docker build -t biomedparse-gpu2 . -f Dockerfile.gpu
```
----------

## Run BiomedParse Web UI (Docker GPU)

Run:

```bash
docker run --gpus all -it --rm -p 7861:7861 `
    -v "${PWD}:/app/BiomedParse" `
    -e PORT=7861 `
    biomedparse-gpu2 bash -c "
        echo '[Inside container] Installing extra Python packages...';
        pip3 install transformers sentencepiece accelerate protobuf gradio nibabel;
        echo '[Inside container] Launching BiomedParse Web UI...';
        python3 /app/BiomedParse/web_ui.py --server_port \$PORT --server_name 0.0.0.0"
```

----------

## Open Web UI

After the container starts, open your browser:

👉 [http://localhost:7861](http://localhost:7861)

You should now see the **BiomedParse Web Interface**.

## Remove Environment

If you want to remove the conda environment after use:
```bash
conda deactivate
conda env remove -n biomedparse_v2
```
----------

## Notes

-   **Docker Desktop must be running** before starting BiomedParse.
-   Model checkpoint is saved inside:
    - `BiomedParse/model_weights/` 
    
-   If you get HuggingFace permission/download errors, run:
    - `huggingface-cli login` 
-   GPU support requires NVIDIA drivers + CUDA installed correctly.
