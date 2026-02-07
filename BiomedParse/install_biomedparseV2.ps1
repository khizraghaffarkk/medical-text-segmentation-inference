# =========================================
# BiomedParse v2 Installation & Inference
# =========================================

Write-Host "========================================="
Write-Host " BiomedParse v2 Installation Script"
Write-Host "========================================="

# Step 1: Clone the repository
Write-Host "[1/6] Cloning BiomedParse repository..."
if (!(Test-Path "./BiomedParse")) {
    git clone https://github.com/microsoft/BiomedParse.git
} else {
    Write-Host "Repository already exists, skipping clone."
}

# Step 2: Create & activate conda environment
Write-Host "[2/6] Creating conda environment: biomedparse_v2 ..."

$envExists = conda env list | Select-String "biomedparse_v2"
if (-not $envExists) {
    conda create -n biomedparse_v2 python=3.10.14 -y
} else {
    Write-Host "Conda environment biomedparse_v2 already exists, skipping creation."
}

# Activate environment
& conda shell.powershell hook | Out-String | Invoke-Expression
conda activate biomedparse_v2

# --- Install Python packages needed for downloading model ---
Write-Host "[2a/6] Installing Python packages for model download..."
python -m pip install --upgrade pip
pip install huggingface_hub

Write-Host "========================================="
Write-Host " BiomedParse v2 Docker GPU Launcher"
Write-Host "========================================="

# --- Step 1: Set paths and variables ---
$localFolder = (Resolve-Path ".\BiomedParse").Path
# --- Create a folder for model weights ---
$modelFolder = Join-Path $localFolder "model_weights"
if (-not (Test-Path $modelFolder)) {
    New-Item -ItemType Directory -Path $modelFolder | Out-Null
}

# Update checkpoint path to point inside model_weights
$checkpointPath = Join-Path $modelFolder "biomedparse_v2.ckpt"

$containerFolder = "/app/BiomedParse"
$imageName = "biomedparse-gpu2"
$hf_url = "https://huggingface.co/microsoft/BiomedParse/resolve/main/biomedparse_v2.ckpt"
$port = 7861

# --- Step 2: Check if Docker image exists ---
# Make sure to start the Docker Engine before running this script. 
$imgExists = docker images -q $imageName
if (-not $imgExists) {
    Write-Host "[1/4] Docker image not found. Building image..."
    docker build -t $imageName "$localFolder" -f "$localFolder\Dockerfile.gpu"
} else {
    Write-Host "[1/4] Docker image exists. Skipping build."
}

# add note: huggingface-cli login

# --- Step 3: Download checkpoint if missing ---
if (-Not (Test-Path $checkpointPath)) {
    Write-Host "[2/4] Downloading BiomedParse model checkpoint using huggingface_hub..."
python -c @"
from huggingface_hub import hf_hub_download

ckpt = hf_hub_download(
    repo_id='microsoft/BiomedParse',
    filename='biomedparse_v2.ckpt',
    local_dir=r'$modelFolder',  # download into model_weights folder
    local_dir_use_symlinks=False
)

print('Downloaded checkpoint:', ckpt)
"@
    } else {
        Write-Host "[2/4] Checkpoint already exists, skipping download."
    }

# --- Step 4: Launch Docker container with GPU ---
Write-Host "[3/4] Starting Docker container with GPU support..."

docker run --gpus all -it --rm -p ${port}:${port} `
    -v "${localFolder}:${containerFolder}" `
    -e PORT=${port} `
    $imageName bash -c "
        echo '[Inside container] Installing extra Python packages...';
        pip3 install transformers sentencepiece accelerate protobuf gradio nibabel;
        echo '[Inside container] Launching BiomedParse Web UI...';
        python3 ${containerFolder}/web_ui.py --server_port \$PORT --server_name 0.0.0.0
    "

Write-Host "[4/4] Done. Open your browser at http://localhost:$port to access BiomedParse."

