"""
Pre-flight check script to verify the OCR pipeline setup.
Run this before running main.py to catch potential issues.
"""

import sys
import os

def check_python_version():
    """Check if Python version is 3.8+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required. Found: {version.major}.{version.minor}")
        return False
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required = ['cv2', 'pytesseract', 'yaml', 'numpy', 'PIL']
    missing = []
    
    for package in required:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'yaml':
                import yaml
            elif package == 'PIL':
                import PIL
            else:
                __import__(package)
            print(f"✓ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} not found")
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    return True

def check_tesseract():
    """Check if Tesseract is installed and accessible"""
    try:
        import pytesseract
        version = pytesseract.get_tesseract_version()
        print(f"✓ Tesseract OCR version: {version}")
        return True
    except Exception as e:
        print(f"❌ Tesseract not found or not configured properly")
        print(f"   Error: {e}")
        print("\n   Install Tesseract:")
        print("   - Windows: https://github.com/UB-Mannheim/tesseract/wiki")
        print("   - macOS: brew install tesseract")
        print("   - Linux: sudo apt-get install tesseract-ocr")
        return False

def check_directories():
    """Check if required directories exist"""
    dirs = ['config', 'src', 'data/raw', 'outputs', 'logs']
    all_exist = True
    
    for d in dirs:
        if os.path.exists(d):
            print(f"✓ Directory exists: {d}/")
        else:
            print(f"⚠️  Directory missing: {d}/ (will be created)")
            all_exist = False
    
    return all_exist

def check_config():
    """Check if config file exists and is valid"""
    config_path = 'config/config.yaml'
    
    if not os.path.exists(config_path):
        print(f"❌ Config file not found: {config_path}")
        return False
    
    try:
        import yaml
        with open(config_path, 'r') as f:
            cfg = yaml.safe_load(f)
        
        required_sections = ['paths', 'preprocessing', 'ocr']
        missing = [s for s in required_sections if s not in cfg]
        
        if missing:
            print(f"❌ Config missing sections: {missing}")
            return False
        
        print(f"✓ Config file valid: {config_path}")
        return True
    except Exception as e:
        print(f"❌ Config file error: {e}")
        return False

def check_images():
    """Check if there are images to process"""
    input_dir = 'data/raw'
    
    if not os.path.exists(input_dir):
        print(f"⚠️  Input directory not found: {input_dir}")
        return False
    
    supported_ext = {'.png', '.jpg', '.jpeg', '.tif', '.tiff', '.bmp'}
    images = [f for f in os.listdir(input_dir) 
              if os.path.splitext(f.lower())[1] in supported_ext]
    
    if not images:
        print(f"⚠️  No images found in {input_dir}")
        print(f"   Supported formats: {', '.join(supported_ext)}")
        return False
    
    print(f"✓ Found {len(images)} image(s) in {input_dir}")
    return True

def main():
    print("=" * 60)
    print("OCR Pipeline Pre-flight Check")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Tesseract OCR", check_tesseract),
        ("Directories", check_directories),
        ("Config File", check_config),
        ("Input Images", check_images),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n[{name}]")
        results.append(check_func())
    
    print("\n" + "=" * 60)
    
    if all(results[:5]):  # First 5 are critical
        print("✅ All critical checks passed! Ready to run OCR pipeline.")
        print("\nRun: python main.py")
        return 0
    else:
        print("❌ Some checks failed. Fix issues above before running.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
