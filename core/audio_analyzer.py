"""音频分析器 - 提取频谱数据用于可视化"""

import os
import shutil
import tempfile

import numpy as np


def _resolve_path(audio_path: str) -> tuple:
    """处理Windows中文路径编码问题：如有非ASCII字符则复制到临时英文路径

    Returns:
        (实际使用的路径, 是否是临时文件)
    """
    try:
        audio_path.encode('ascii')
        return audio_path, False  # 纯ASCII路径直接返回
    except UnicodeEncodeError:
        # 包含中文/非ASCII字符，复制到临时路径
        ext = os.path.splitext(audio_path)[1] or '.mp3'
        fd, tmp_path = tempfile.mkstemp(prefix='mp3st_', suffix=ext)
        os.close(fd)
        shutil.copy2(audio_path, tmp_path)
        return tmp_path, True


class AudioAnalyzer:
    """分析MP3音频，生成与视频帧对齐的频谱数据"""

    def __init__(self, audio_path: str, fps: int = 30, n_bands: int = 72):
        """
        Args:
            audio_path: MP3文件路径
            fps: 视频帧率
            n_bands: 频谱柱数
        """
        self.audio_path = audio_path
        self._resolved_path, self._is_tmp = _resolve_path(audio_path)
        self.fps = fps
        self.n_bands = n_bands
        self.sr = None
        self.y = None
        self.duration = 0
        self.spectra = None

    def analyze(self) -> np.ndarray:
        """分析音频并返回频谱数据

        Returns:
            spectra: shape为 (n_frames, n_bands) 的numpy数组，值域[0,1]
        """
        try:
            import librosa
        except ImportError:
            # 回退：生成随机模拟数据
            result = self._fallback_analyze()
            self._cleanup()
            return result

        try:
            # 加载音频（使用解析后的路径，处理中文编码问题）
            self.y, self.sr = librosa.load(self._resolved_path, sr=None, mono=True)
            self.duration = len(self.y) / self.sr

            # 计算STFT
            hop_length = int(self.sr / self.fps)
            n_fft = 2048

            D = np.abs(librosa.stft(self.y, n_fft=n_fft, hop_length=hop_length))
            # 转换为分贝尺度
            D_db = librosa.amplitude_to_db(D, ref=np.max)

            # 归一化到 [0, 1]
            D_norm = (D_db + 80) / 80  # 假设动态范围约80dB
            D_norm = np.clip(D_norm, 0, 1)

            # 将频率轴映射到对数刻度，并分频带
            n_freqs = D_norm.shape[0]
            freqs = librosa.fft_frequencies(sr=self.sr, n_fft=n_fft)

            # 对数频带划分（低频分辨率更高）
            band_edges = np.logspace(
                np.log10(max(20, freqs[1])),
                np.log10(min(20000, freqs[-1])),
                self.n_bands + 1
            )

            n_frames = D_norm.shape[1]
            spectra = np.zeros((n_frames, self.n_bands), dtype=np.float32)

            for i in range(self.n_bands):
                low, high = band_edges[i], band_edges[i + 1]
                mask = (freqs >= low) & (freqs < high)
                if mask.any():
                    spectra[:, i] = D_norm[mask, :].mean(axis=0)

            # 二次平滑处理
            spectra = np.power(spectra, 0.7)  # 伽马校正，增强低能量可见度
            self.spectra = spectra
            return spectra
        finally:
            self._cleanup()

    def _fallback_analyze(self) -> np.ndarray:
        """当librosa不可用时，生成基于音频时域能量的模拟频谱"""
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_mp3(self._resolved_path)
            self.duration = len(audio) / 1000.0
            samples = np.array(audio.get_array_of_samples(), dtype=np.float32)

            if audio.channels == 2:
                samples = samples.reshape(-1, 2).mean(axis=1)

            # 归一化
            samples = samples / np.max(np.abs(samples) + 1e-8)

            # 每帧计算RMS能量
            samples_per_frame = int(len(samples) / (self.duration * self.fps))
            n_frames = int(self.duration * self.fps)

            spectra = np.zeros((n_frames, self.n_bands), dtype=np.float32)

            for i in range(n_frames):
                start = i * samples_per_frame
                end = start + samples_per_frame
                frame = samples[start:end]
                rms = np.sqrt(np.mean(frame ** 2))

                # 用随机分布模拟频谱形状（低频更多能量）
                weights = np.exp(-np.linspace(0, 3, self.n_bands))
                noise = np.random.random(self.n_bands) * 0.3
                band_vals = weights * rms + noise * (1 - weights)
                spectra[i] = np.clip(band_vals, 0, 1)

            self.spectra = spectra
            return spectra

        except Exception:
            # 最终回退：纯随机数据
            self.duration = 180  # 假设3分钟
            n_frames = int(self.duration * self.fps)
            spectra = np.random.random((n_frames, self.n_bands)).astype(np.float32) * 0.5
            self.spectra = spectra
            return spectra
        finally:
            self._cleanup()

    def _cleanup(self):
        """清理临时文件"""
        if self._is_tmp and os.path.exists(self._resolved_path):
            try:
                os.remove(self._resolved_path)
            except Exception:
                pass

    def get_spectrum_at_frame(self, frame_idx: int, smoothing: float = 0.3) -> np.ndarray:
        """获取指定帧的频谱数据（带平滑）"""
        if self.spectra is None:
            return np.zeros(self.n_bands, dtype=np.float32)

        if frame_idx < 0:
            frame_idx = 0
        if frame_idx >= len(self.spectra):
            frame_idx = len(self.spectra) - 1

        current = self.spectra[frame_idx]

        # 简单的时域平滑
        if frame_idx > 0 and smoothing > 0:
            prev = self.spectra[frame_idx - 1]
            current = prev * smoothing + current * (1 - smoothing)

        return current
