$ErrorActionPreference = "Stop"
# -----------------------------
# Configuration
# -----------------------------
$ENV_NAME = "voxtell"
$PYTHON_VERSION = "3.12"
$REPO_URL = "https://github.com/MIC-DKFZ/napari-voxtell"
$REPO_DIR = "napari-voxtell"
$MODEL_NAME = "voxtell_v1.1"
$DOWNLOAD_DIR = ".\voxtell_models"

Write-Host "========================================="
Write-Host " VoxTell + Napari Installation Script"
Write-Host "========================================="

# -----------------------------
# Check conda
# -----------------------------
if (-not (Get-Command conda -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Conda not found. Please install Miniconda/Anaconda first."
    exit 1
}

Write-Host "`n[1/6] Creating conda environment: $ENV_NAME ..."
conda create -n $ENV_NAME python=$PYTHON_VERSION -y

Write-Host "`n[2/6] Activating environment: $ENV_NAME ..."
conda activate $ENV_NAME

Write-Host "`n[3/6] Installing PyTorch CUDA 12.8 wheels ..."
python -m pip install --upgrade pip
pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128

# -----------------------------
# Clone repo
# -----------------------------
if (-not (Test-Path $REPO_DIR)) {
    Write-Host "`n[4/6] Cloning napari-voxtell repository..."
    git clone $REPO_URL
} else {
    Write-Host "`n[4/6] Repo already exists, skipping clone..."
}

# Move extra files into cloned directory
Write-Host "`nMoving extra files into $REPO_DIR..."
$filesToMove = @(
    "cli_inference_visualize.py",
    "cli_slices_inference_visualize.py",
    "install_voxtell.ps1",
    "README.md"
)

foreach ($file in $filesToMove) {
    if (Test-Path ".\$file") {
        Move-Item ".\$file" ".\$REPO_DIR\" -Force
        Write-Host "Moved $file"
    } else {
        Write-Host "File $file not found in current directory, skipping..."
    }
}

Set-Location $REPO_DIR

Write-Host "`nInstalling napari-voxtell (editable mode)..."
pip install -e .

# Create input folder here
if (-not (Test-Path ".\input")) {
    New-Item -ItemType Directory -Path ".\input" | Out-Null
    Write-Host "Created empty input folder: .\input"
}
# -----------------------------
# Download model weights
# -----------------------------
$downloadChoice = Read-Host "`nDo you want to download VoxTell weights? (Needed for command line inference with multiple prompts) [y/n]"
if ($downloadChoice -eq "y") {

    Write-Host "`nDownloading VoxTell model weights..."

    python -c @"
from huggingface_hub import snapshot_download

MODEL_NAME = '$MODEL_NAME'
DOWNLOAD_DIR = r'$DOWNLOAD_DIR'

download_path = snapshot_download(
    repo_id='mrokuss/VoxTell',
    allow_patterns=[f'{MODEL_NAME}/*', '*.json'],
    local_dir=DOWNLOAD_DIR
)

print('Downloaded to:', download_path)
"@

}

# -----------------------------
# Launch napari
# -----------------------------
$napariChoice = Read-Host "`nDo you want to launch Napari now? [y/n]"
if ($napariChoice -eq "y") {
    Write-Host "`nLaunching Napari..."
    napari -w napari-voxtell
}

# -----------------------------
# CLI inference
# -----------------------------
$cliChoice = Read-Host "`nDo you want to run CLI inference now? [y/n]"
if ($cliChoice -eq "y") {

    $inputFile = Read-Host "Enter input NIfTI file path (example: ./input/case001.nii.gz)"
    $outputDir = Read-Host "Enter output folder path (example: ./output_folder)"

    Write-Host "`nRunning VoxTell inference..."

    voxtell-predict `
        -i "$inputFile" `
        -o "$outputDir" `
        -m "$DOWNLOAD_DIR\$MODEL_NAME" `
        -p "liver" "spleen" "kidneys" "stomach" "aorta" `
        --save-combined
}

Write-Host "`n========================================="
Write-Host " Installation Completed!"
Write-Host "========================================="
Write-Host "`nTo use later:"
Write-Host "conda activate $ENV_NAME"
Write-Host "napari -w napari-voxtell"
