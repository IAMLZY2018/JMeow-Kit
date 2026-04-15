# -*- coding: utf-8 -*-
"""
GPU诊断脚本
检查CUDA和GPU是否可用
"""
import sys
import io

# 设置UTF-8输出
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 60)
print("GPU 诊断报告")
print("=" * 60)

# 1. 检查PyTorch
print("\n【1. PyTorch 检查】")
try:
    import torch
    print(f"✅ PyTorch 已安装")
    print(f"   版本: {torch.__version__}")
    print(f"   CUDA版本: {torch.version.cuda if hasattr(torch.version, 'cuda') else 'N/A'}")
    
    # 检查是否是CPU版本
    if '+cpu' in torch.__version__:
        print(f"   ⚠️ 当前是CPU版本，需要安装GPU版本")
    elif '+cu' in torch.__version__:
        print(f"   ✅ 当前是GPU版本")
    
except ImportError:
    print("❌ PyTorch 未安装")
    print("   安装命令: pip install torch torchvision torchaudio")
    sys.exit(1)

# 2. 检查CUDA
print("\n【2. CUDA 检查】")
try:
    cuda_available = torch.cuda.is_available()
    print(f"CUDA 可用: {cuda_available}")
    
    if cuda_available:
        print(f"✅ CUDA 可用")
        print(f"   CUDA 版本: {torch.version.cuda}")
        print(f"   GPU 数量: {torch.cuda.device_count()}")
        
        for i in range(torch.cuda.device_count()):
            print(f"   GPU {i}: {torch.cuda.get_device_name(i)}")
            print(f"   显存: {torch.cuda.get_device_properties(i).total_memory / 1024**3:.2f} GB")
    else:
        print("❌ CUDA 不可用")
        print("\n可能原因:")
        print("1. 安装的是PyTorch CPU版本")
        print("2. CUDA未安装或版本不匹配")
        print("3. 显卡驱动未更新")
        
except Exception as e:
    print(f"❌ CUDA 检查失败: {str(e)}")

# 3. 检查nvidia-smi
print("\n【3. nvidia-smi 检查】")
import subprocess
try:
    result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print("✅ nvidia-smi 可用")
        # 提取关键信息
        lines = result.stdout.split('\n')
        for line in lines:
            if 'CUDA Version' in line:
                print(f"   {line.strip()}")
            elif 'Driver Version' in line:
                print(f"   {line.strip()}")
    else:
        print("❌ nvidia-smi 不可用")
except FileNotFoundError:
    print("❌ nvidia-smi 未找到")
    print("   可能原因: NVIDIA驱动未安装")
except Exception as e:
    print(f"❌ nvidia-smi 检查失败: {str(e)}")

# 4. 解决方案
print("\n" + "=" * 60)
print("解决方案")
print("=" * 60)

if not torch.cuda.is_available():
    print("\n【安装PyTorch GPU版本】")
    print("\n方法1: 卸险操作，会卸载当前PyTorch")
    print("  pip uninstall torch torchvision torchaudio")
    print("  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
    
    print("\n方法2: 安全操作，创建新虚拟环境")
    print("  python -m venv venv_gpu")
    print("  venv_gpu\\Scripts\\activate  # Windows")
    print("  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
    
    print("\n【CUDA版本选择】")
    print("  cu121: CUDA 12.1 (推荐)")
    print("  cu118: CUDA 11.8")
    print("  cu117: CUDA 11.7")
    
    print("\n【验证安装】")
    print("  python -c \"import torch; print(torch.cuda.is_available())\"")
else:
    print("\n✅ GPU 可用，无需修复")

print("\n" + "=" * 60)
