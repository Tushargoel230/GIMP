"""PyTorch mutation pathogenicity prediction model.

Implements a learnable embedding-based MLP for predicting
mutation pathogenicity scores.
"""

import torch
import torch.nn as nn
from pathlib import Path
from typing import Optional, Tuple

from ..utils.logger import get_logger
from ..utils.device import device_manager
from ..utils.config import config

logger = get_logger("gmip.models.mutation_model")


class MutationPredictor(nn.Module):
    """Neural network for predicting mutation pathogenicity.
    
    Architecture:
    - Embedding layer (learns token representations)
    - 3-layer MLP with dropout
    - Sigmoid output (0.0-1.0 pathogenicity score)
    """
    
    def __init__(
        self,
        vocab_size: int,
        embedding_dim: int = 64,
        hidden_dim: int = 128,
        num_layers: int = 3,
        dropout: float = 0.2,
    ) -> None:
        """Initialize model.
        
        Args:
            vocab_size: Size of token vocabulary
            embedding_dim: Embedding dimension
            hidden_dim: Hidden layer dimension
            num_layers: Number of hidden layers (excluding embedding and output)
            dropout: Dropout probability
        """
        super().__init__()
        
        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.dropout_p = dropout
        
        # Embedding layer
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        
        # MLP layers
        layers = []
        in_features = embedding_dim
        
        for i in range(num_layers):
            layers.append(nn.Linear(in_features, hidden_dim))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout))
            in_features = hidden_dim
        
        # Output layer
        layers.append(nn.Linear(hidden_dim, 1))
        layers.append(nn.Sigmoid())  # Bound output to [0, 1]
        
        self.mlp = nn.Sequential(*layers)
        
        self._initialize_weights()
        logger.info(f"Initialized MutationPredictor model")
    
    def forward(self, token_ids: torch.Tensor) -> torch.Tensor:
        """Forward pass.
        
        Args:
            token_ids: Batch of token sequences (B x T)
        
        Returns:
            Pathogenicity scores (B x 1)
        """
        # Embed tokens
        embeddings = self.embedding(token_ids)  # (B x T x E)
        
        # Mean pooling across sequence
        mask = (token_ids != 0).unsqueeze(-1).float()  # Ignore padding
        pooled = (embeddings * mask).sum(dim=1) / (mask.sum(dim=1) + 1e-8)  # (B x E)
        
        # MLP
        output = self.mlp(pooled)  # (B x 1)
        
        return output
    
    def _initialize_weights(self) -> None:
        """Initialize weights with Xavier uniform."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Embedding):
                nn.init.normal_(module.weight, mean=0.0, std=0.02)
    
    def save(self, path: Path) -> None:
        """Save model checkpoint.
        
        Args:
            path: Path to save checkpoint
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        checkpoint = {
            "model_state_dict": self.state_dict(),
            "vocab_size": self.vocab_size,
            "embedding_dim": self.embedding_dim,
            "hidden_dim": self.hidden_dim,
            "num_layers": self.num_layers,
            "dropout": self.dropout_p,
        }
        torch.save(checkpoint, path)
        logger.info(f"Saved model checkpoint to {path}")
    
    @classmethod
    def load(cls, path: Path, device: Optional[torch.device] = None) -> "MutationPredictor":
        """Load model checkpoint.
        
        Args:
            path: Path to checkpoint
            device: Device to load on
        
        Returns:
            Loaded model
        """
        if device is None:
            device = device_manager.get_device()
        
        checkpoint = torch.load(path, map_location=device)
        
        model = cls(
            vocab_size=checkpoint["vocab_size"],
            embedding_dim=checkpoint["embedding_dim"],
            hidden_dim=checkpoint["hidden_dim"],
            num_layers=checkpoint["num_layers"],
            dropout=checkpoint["dropout"],
        )
        
        model.load_state_dict(checkpoint["model_state_dict"])
        model = model.to(device)
        model.eval()
        
        logger.info(f"Loaded model checkpoint from {path}")
        return model
    
    def get_config(self) -> dict:
        """Get model configuration."""
        return {
            "vocab_size": self.vocab_size,
            "embedding_dim": self.embedding_dim,
            "hidden_dim": self.hidden_dim,
            "num_layers": self.num_layers,
            "dropout": self.dropout_p,
        }


def create_model(vocab_size: int) -> MutationPredictor:
    """Create a mutation predictor model with default config.
    
    Args:
        vocab_size: Vocabulary size
    
    Returns:
        Initialized model
    """
    model = MutationPredictor(
        vocab_size=vocab_size,
        embedding_dim=config.model.embedding_dim,
        hidden_dim=config.model.hidden_dim,
        num_layers=config.model.num_layers,
        dropout=config.model.dropout,
    )
    
    device = device_manager.get_device()
    model = model.to(device)
    
    return model
