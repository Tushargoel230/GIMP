"""Model utilities including prediction and batch processing."""

import torch
import numpy as np
from typing import List, Tuple, Dict, Optional

from ..utils.logger import get_logger
from ..utils.device import device_manager
from .mutation_model import MutationPredictor

logger = get_logger("gmip.models.model_utils")


class ModelPredictor:
    """Wrapper for model inference with batching and device management."""
    
    def __init__(self, model: MutationPredictor) -> None:
        """Initialize predictor.
        
        Args:
            model: Trained MutationPredictor model
        """
        self.model = model
        self.device = device_manager.get_device()
        self.model = self.model.to(self.device)
        self.model.eval()
    
    def predict(
        self,
        token_sequences: List[List[int]],
        batch_size: int = 32,
        return_numpy: bool = True
    ) -> np.ndarray:
        """Predict pathogenicity scores for multiple mutations.
        
        Args:
            token_sequences: List of token sequences
            batch_size: Batch size for inference
            return_numpy: Return numpy array
        
        Returns:
            Array of pathogenicity scores (N x 1)
        """
        predictions = []
        
        with torch.no_grad():
            for i in range(0, len(token_sequences), batch_size):
                batch_tokens = token_sequences[i:i+batch_size]
                
                # Pad sequences to max length in batch
                max_len = max(len(seq) for seq in batch_tokens)
                padded = [seq + [0]*(max_len - len(seq)) for seq in batch_tokens]
                
                # Convert to tensor
                tensor = torch.LongTensor(padded).to(self.device)
                
                # Predict
                scores = self.model(tensor)
                
                predictions.append(scores.cpu().numpy())
        
        result = np.concatenate(predictions, axis=0)
        
        if return_numpy:
            return result
        else:
            return result.tolist()
    
    def predict_single(self, token_sequence: List[int]) -> float:
        """Predict pathogenicity for single mutation.
        
        Args:
            token_sequence: Token sequence
        
        Returns:
            Pathogenicity score (0.0-1.0)
        """
        scores = self.predict([token_sequence])
        return float(scores[0, 0])


class UncertaintyEstimator:
    """Estimate model uncertainty using MC dropout or ensemble methods."""
    
    def __init__(self, model: MutationPredictor, n_monte_carlo: int = 10) -> None:
        """Initialize estimator.
        
        Args:
            model: Model to use for uncertainty estimation
            n_monte_carlo: Number of MC dropout samples
        """
        self.model = model
        self.n_monte_carlo = n_monte_carlo
        self.device = device_manager.get_device()
    
    def estimate_uncertainty(
        self,
        token_sequences: List[List[int]],
        batch_size: int = 32
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Estimate mean and uncertainty for predictions.
        
        Args:
            token_sequences: List of token sequences
            batch_size: Batch size
        
        Returns:
            Tuple of (mean_predictions, std_predictions)
        """
        predictions = []
        
        # Run multiple forward passes with dropout enabled
        for _ in range(self.n_monte_carlo):
            self.model.train()  # Enable dropout
            
            with torch.no_grad():
                for i in range(0, len(token_sequences), batch_size):
                    batch_tokens = token_sequences[i:i+batch_size]
                    max_len = max(len(seq) for seq in batch_tokens)
                    padded = [seq + [0]*(max_len - len(seq)) for seq in batch_tokens]
                    tensor = torch.LongTensor(padded).to(self.device)
                    scores = self.model(tensor)
                    predictions.append(scores.cpu().numpy())
        
        self.model.eval()
        
        # Stack predictions: (n_mc x n_samples x 1)
        all_predictions = np.array([p for batch in predictions for p in batch]).reshape(
            self.n_monte_carlo, len(token_sequences), 1
        )
        
        mean = all_predictions.mean(axis=0)
        std = all_predictions.std(axis=0)
        
        return mean, std


class EmbeddingExtractor:
    """Extract learned embeddings from model."""
    
    def __init__(self, model: MutationPredictor) -> None:
        """Initialize extractor.
        
        Args:
            model: MutationPredictor model
        """
        self.model = model
        self.device = device_manager.get_device()
    
    def get_token_embeddings(self) -> np.ndarray:
        """Get all token embeddings.
        
        Returns:
            Embedding matrix (vocab_size x embedding_dim)
        """
        with torch.no_grad():
            embeddings = self.model.embedding.weight.cpu().numpy()
        return embeddings
    
    def get_sequence_embedding(self, token_sequence: List[int]) -> np.ndarray:
        """Get pooled embedding for a sequence.
        
        Args:
            token_sequence: Token sequence
        
        Returns:
            Pooled embedding vector
        """
        with torch.no_grad():
            tensor = torch.LongTensor([token_sequence]).to(self.device)
            embeddings = self.model.embedding(tensor)  # (1 x T x E)
            
            # Mean pooling
            mask = (tensor != 0).unsqueeze(-1).float()
            pooled = (embeddings * mask).sum(dim=1) / (mask.sum(dim=1) + 1e-8)
            
            return pooled.cpu().numpy()[0]
