#!/usr/bin/env pwsh
<#
.SYNOPSIS
Run the test suite for the octmini package.

.DESCRIPTION
This script sets up a Python virtual environment (if needed), installs dependencies,
and runs all tests with detailed output.

.EXAMPLE
.\run_tests.ps1
#>

# Set error handling to stop on first error
$ErrorActionPreference = "Stop"

# Get the directory where this script is located
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $scriptDir

try {
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "octmini Test Suite" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""

    # Check if Python is available
    Write-Host "Checking Python installation..." -ForegroundColor Yellow
    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonCmd) {
        Write-Error "Python is not installed or not in PATH"
    }
    $pythonVersion = & python --version 2>&1
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
    Write-Host ""

    # Set up virtual environment
    $venvDir = ".venv"
    if (-not (Test-Path $venvDir)) {
        Write-Host "Creating virtual environment..." -ForegroundColor Yellow
        & python -m venv $venvDir
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Failed to create virtual environment"
        }
        Write-Host "Virtual environment created at $venvDir" -ForegroundColor Green
    } else {
        Write-Host "Using existing virtual environment at $venvDir" -ForegroundColor Green
    }
    Write-Host ""

    # Activate virtual environment
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    $activateScript = Join-Path $venvDir "Scripts\Activate.ps1"
    & $activateScript
    Write-Host "Virtual environment activated" -ForegroundColor Green
    Write-Host ""

    # Install dependencies (if any)
    Write-Host "Checking dependencies..." -ForegroundColor Yellow
    # Currently no external dependencies needed, but kept for future extensibility
    Write-Host "No external dependencies to install" -ForegroundColor Green
    Write-Host ""

    # Run tests using unittest (built-in, no external dependencies)
    Write-Host "Running tests..." -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""

    & python -m unittest discover -s tests -p "test_*.py" -v
    $testExitCode = $LASTEXITCODE

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan

    if ($testExitCode -eq 0) {
        Write-Host "All tests passed!" -ForegroundColor Green
    } else {
        Write-Host "Some tests failed (exit code: $testExitCode)" -ForegroundColor Red
    }

    exit $testExitCode

} finally {
    Pop-Location
}
