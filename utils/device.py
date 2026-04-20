"""PyTorch device management for GMIP.

Handles detection and selection of compute devices
(CPU, CUDA, MPS) with fallback mechanisms.
"""

import torch
from typing import Literal

from .logger import get_logger

logger = get_logger("gmip.device")


class DeviceManager:
    """Manage PyTorch device selection and availability."""
    
    @staticmethod
    def get_device() -> torch.device:
        """Get best available device (CUDA > MPS > CPU).
        
        Returns:
            torch.device: Selected device
        """
        if torch.cuda.is_available():
            device = torch.device("cuda")
            logger.info(
                f"Using CUDA device: {torch.cuda.get_device_name(0)}",
                extra={"context": {"device": "cuda"}}
            )
            return device
        
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            device = torch.device("mps")
            logger.info("Using MPS device (Apple Silicon)", extra={"context": {"device": "mps"}})
            return device
        
        else:
            device = torch.device("cpu")
            logger.warning(
                "Using CPU device (no CUDA/MPS available)",
                extra={"context": {"device": "cpu"}}
            )
            return device
    
    @staticmethod
    def get_device_info() -> dict:
        """Get detailed device information.
        
        Returns:
            Dictionary with device information
        """
        info = {
            "device": str(DeviceManager.get_device()),
            "cuda_available": torch.cuda.is_available(),
            "mps_available": hasattr(torch.backends, "mps") and torch.backends.mps.is_available(),
            "pytorch_version": torch.__version__,
        }
        
        if torch.cuda.is_available():
            info["cuda_version"] = torch.version.cuda
            info["gpu_count"] = torch.cuda.device_count()
            info["gpu_names"] = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
            info["gpu_memory_gb"] = [torch.cuda.get_device_properties(i).total_memory / 1e9 for i in range(torch.cuda.device_count())]
        
        return info
    
    @staticmethod
    def to_device(tensor: torch.Tensor, device: str = "auto") -> torch.Tensor:
        """Move tensor to specified device.
        
        Args:
            tensor: Input tensor
            device: Target device ('auto', 'cuda', 'cpu', 'mps')
        
        Returns:
            Tensor on target device
        """
        if device == "auto":
            device_obj = DeviceManager.get_device()
        else:
            device_obj = torch.device(device)
        
        return tensor.to(device_obj)


# Global device instance
device_manager = DeviceManager()
