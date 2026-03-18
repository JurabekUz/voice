import os
import h5py
import json
import torch
import librosa
import numpy as np
from typing import Dict, Any
import torch.nn as nn
from utils.exceptions import CommonException as AudioServiceException


class AudioCNN(nn.Module):
    """
    Ovozni klassifikatsiya qiluvchi CNN arxitekturasi.
    Jupyter Notebook'dagi original state_dict bilan 100% mos kelishi uchun
    block1, block2, block3, block4 strukturasida qoldirildi.
    """

    def __init__(self, num_classes: int, in_channels: int = 3):
        super().__init__()

        def conv_block(ic, oc):
            return nn.Sequential(
                nn.Conv2d(ic, oc, 3, padding=1, bias=False),
                nn.BatchNorm2d(oc), nn.ReLU(inplace=True),
                nn.Conv2d(oc, oc, 3, padding=1, bias=False),
                nn.BatchNorm2d(oc), nn.ReLU(inplace=True),
                nn.Dropout2d(0.1), nn.MaxPool2d(2)
            )

        self.block1 = conv_block(in_channels, 32)
        self.block2 = conv_block(32, 64)
        self.block3 = conv_block(64, 128)
        self.block4 = conv_block(128, 256)

        self.gap = nn.AdaptiveAvgPool2d(1)

        self.classifier = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(256, 512),
            nn.BatchNorm1d(512),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.2),
            nn.Linear(256, num_classes)
        )

    def forward(self, x):
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        x = self.block4(x)
        x = self.gap(x).view(x.size(0), -1)
        return self.classifier(x)


class AudioInferenceService:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self._model = None
        self._load_model()

    def _load_model(self):
        if not os.path.exists(self.model_path):
            raise AudioServiceException(f"Model fayli topilmadi: {self.model_path}")
        try:
            with h5py.File(self.model_path, 'r') as f:
                metadata = f['metadata'].attrs
                self.class_names = json.loads(metadata['class_names'])
                self.num_classes = int(metadata['num_classes'])
                self.sample_rate = int(metadata['sample_rate'])
                self.duration = float(metadata['duration'])

                self._model = AudioCNN(self.num_classes).to(self.device)

                state_dict = {}

                def _load_weights(name, obj):
                    if isinstance(obj, h5py.Dataset):
                        state_dict[name.replace('/', '.')] = torch.tensor(obj[()])

                f['model_weights'].visititems(_load_weights)

                self._model.load_state_dict(state_dict)
                self._model.eval()
        except Exception as e:
            raise AudioServiceException(f"Modelni yuklashda xatolik: {str(e)}")

    def _extract_features(self, y: np.ndarray) -> torch.Tensor:
        # Notebook dagi xuddi o'sha MFCC / Mel jarayonlari
        mfcc = librosa.feature.mfcc(y=y, sr=self.sample_rate, n_mfcc=40, n_fft=2048, hop_length=512)
        delta = librosa.feature.delta(mfcc)
        mel = librosa.power_to_db(
            librosa.feature.melspectrogram(y=y, sr=self.sample_rate, n_mels=128, n_fft=2048, hop_length=512),
            ref=np.max
        )

        def norm(x): return (x - x.mean()) / (x.std() + 1e-8)

        T = mfcc.shape[1]
        mel_r = librosa.util.fix_length(mel, size=T, axis=1)
        feat = np.stack([norm(mfcc[:40, :T]), norm(delta[:40, :T]), norm(mel_r[:40, :T])], axis=0).astype(np.float32)
        return torch.FloatTensor(feat).unsqueeze(0).to(self.device)

    def predict(self, file_path: str, tta_n: int = 3) -> Dict[str, Any]:
        try:
            y, _ = librosa.load(file_path, sr=self.sample_rate, duration=self.duration, mono=True)
            target_len = int(self.sample_rate * self.duration)
            if len(y) < target_len:
                y = np.pad(y, (0, target_len - len(y)))
            y = y[:target_len]

            all_probs = []
            with torch.no_grad():
                for i in range(tta_n):
                    y_aug = y + (0.002 * np.random.randn(len(y)) if i > 0 else 0)
                    feat = self._extract_features(y_aug)
                    outputs = self._model(feat)
                    probs = torch.softmax(outputs, dim=1).cpu().numpy()[0]
                    all_probs.append(probs)

            avg_probs = np.mean(all_probs, axis=0)
            class_idx = int(np.argmax(avg_probs))

            return {
                "idx": class_idx,
                "label": self.class_names[class_idx],
                "confidence": round(float(avg_probs[class_idx]), 4),
                "audio_features": {
                    "class_probabilities": {name: round(float(p), 4) for name, p in zip(self.class_names, avg_probs)},
                    "sample_rate_used": self.sample_rate,
                }
            }
        except Exception as e:
            raise AudioServiceException(f"Ovoz faylini ishlashda xatolik: {str(e)}")


# KESH XOTIRASI (Singleton o'rniga Factory)
class ModelRegistry:
    _services = {}

    @classmethod
    def get_service(cls, model_path: str) -> AudioInferenceService:
        """
        Agar model xotirada bo'lmasa uni yuklaydi, agar bo'lsa darhol javob qaytaradi.
        """
        if model_path not in cls._services:
            cls._services[model_path] = AudioInferenceService(model_path)
        return cls._services[model_path]