# -*- coding: utf-8 -*-
"""
视频/音频转文字服务模块
支持视频和音频文件的语音识别转写
"""
import os
import subprocess
import tempfile
import shutil
import time
from pathlib import Path
from typing import Optional, Tuple, List, Dict
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranscriptionService:
    """转写服务类"""
    
    # 支持的视频格式
    VIDEO_FORMATS = ['.mp4', '.mkv', '.mov', '.avi', '.flv', '.wmv']
    
    # 支持的音频格式
    AUDIO_FORMATS = ['.mp3', '.wav', '.m4a', '.flac', '.aac', '.ogg']
    
    # 支持的模型大小
    MODEL_SIZES = ['tiny', 'base', 'small', 'medium', 'large', 'large-v2', 'large-v3']
    
    def __init__(self):
        self.model = None
        self.model_size = None
        self.device = None
        self.compute_type = None
        self.opencc = None
        
        # 初始化OpenCC（繁简转换）
        try:
            from opencc import OpenCC
            self.opencc = OpenCC('t2s')  # 繁转简
            logger.info("OpenCC初始化成功，支持繁简转换")
        except ImportError:
            logger.warning("OpenCC未安装，无法进行繁简转换。安装命令: pip install opencc")
        except Exception as e:
            logger.warning(f"OpenCC初始化失败: {str(e)}")
    
    @staticmethod
    def check_ffmpeg() -> bool:
        """检查ffmpeg是否可用"""
        try:
            result = subprocess.run(
                ['ffmpeg', '-version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False
    
    @staticmethod
    def check_gpu() -> bool:
        """检查是否有可用的GPU（用于faster-whisper）"""
        try:
            import torch
            if torch.cuda.is_available():
                # 获取GPU信息
                gpu_count = torch.cuda.device_count()
                gpu_name = torch.cuda.get_device_name(0) if gpu_count > 0 else "Unknown"
                logger.info(f"检测到GPU: {gpu_name}, 数量: {gpu_count}")
                return True
            return False
        except Exception as e:
            logger.warning(f"GPU检测失败: {str(e)}")
            return False
    
    @staticmethod
    def check_pytorch_gpu_version() -> Tuple[bool, str]:
        """
        检查PyTorch是否是GPU版本
        
        Returns:
            (is_gpu_version, message): 是否是GPU版本和消息
        """
        try:
            import torch
            version = torch.__version__
            
            # 检查版本后缀
            if '+cu' in version:
                return True, f"PyTorch GPU版本 ({version})"
            elif '+cpu' in version:
                return False, f"PyTorch CPU版本 ({version})，需要安装GPU版本"
            else:
                # 没有后缀，检查CUDA是否可用
                if torch.cuda.is_available():
                    return True, f"PyTorch GPU版本 ({version})"
                else:
                    return False, f"PyTorch版本 ({version})，CUDA不可用"
        except ImportError:
            return False, "PyTorch未安装"
    
    @staticmethod
    def get_supported_formats() -> List[str]:
        """获取所有支持的格式"""
        return TranscriptionService.VIDEO_FORMATS + TranscriptionService.AUDIO_FORMATS
    
    @staticmethod
    def is_video_file(file_path: str) -> bool:
        """判断是否为视频文件"""
        ext = Path(file_path).suffix.lower()
        return ext in TranscriptionService.VIDEO_FORMATS
    
    @staticmethod
    def is_audio_file(file_path: str) -> bool:
        """判断是否为音频文件"""
        ext = Path(file_path).suffix.lower()
        return ext in TranscriptionService.AUDIO_FORMATS
    
    @staticmethod
    def is_supported_file(file_path: str) -> bool:
        """判断是否为支持的文件格式"""
        return TranscriptionService.is_video_file(file_path) or TranscriptionService.is_audio_file(file_path)
    
    def load_model(self, model_size: str = 'base', use_gpu: bool = True, progress_callback=None) -> Tuple[bool, str]:
        """
        加载faster-whisper模型
        
        Args:
            model_size: 模型大小 (tiny/base/small/medium/large)
            use_gpu: 是否使用GPU加速
            progress_callback: 进度回调函数
        
        Returns:
            (success, message): 成功状态和消息
        """
        try:
            if progress_callback:
                progress_callback("正在加载模型...")
            
            # 检查模型大小是否有效
            if model_size not in self.MODEL_SIZES:
                return False, f"不支持的模型大小: {model_size}，支持的模型: {', '.join(self.MODEL_SIZES)}"
            
            # 检查是否使用GPU
            if use_gpu:
                # 检查CUDA是否可用
                if self.check_gpu():
                    self.device = "cuda"
                    self.compute_type = "float16"
                    if progress_callback:
                        progress_callback("✅ 检测到GPU，使用CUDA加速 (device=cuda, compute_type=float16)")
                else:
                    self.device = "cpu"
                    self.compute_type = "int8"
                    if progress_callback:
                        progress_callback("⚠️ 未检测到GPU，使用CPU模式 (device=cpu, compute_type=int8)")
            else:
                # 用户主动选择CPU模式
                self.device = "cpu"
                self.compute_type = "int8"
                if progress_callback:
                    progress_callback("使用CPU模式 (device=cpu, compute_type=int8)")
            
            # 使用faster-whisper
            from faster_whisper import WhisperModel
            if progress_callback:
                progress_callback(f"正在加载faster-whisper {model_size}模型...")
            
            self.model = WhisperModel(
                model_size,
                device=self.device,
                compute_type=self.compute_type
            )
            self.model_size = model_size
            
            # 记录模型加载信息
            logger.info(f"faster-whisper模型加载成功: {model_size}, device={self.device}, compute_type={self.compute_type}")
            if progress_callback:
                progress_callback(f"✅ 模型加载成功 (device={self.device}, compute_type={self.compute_type})")
            
            return True, f"模型加载成功 (faster-whisper {model_size}, {self.device})"
        
        except ImportError:
            error_msg = "faster-whisper未安装，请运行: pip install faster-whisper"
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            logger.error(f"模型加载失败: {str(e)}")
            return False, f"模型加载失败: {str(e)}"
    
    def extract_audio(self, video_path: str, output_path: Optional[str] = None, 
                      progress_callback=None) -> Tuple[bool, str, Optional[str]]:
        """
        从视频文件中提取音频
        
        Args:
            video_path: 视频文件路径
            output_path: 输出音频路径（可选）
            progress_callback: 进度回调函数
        
        Returns:
            (success, message, audio_path): 成功状态、消息和音频路径
        """
        try:
            if not os.path.exists(video_path):
                return False, f"文件不存在: {video_path}", None
            
            if progress_callback:
                progress_callback("正在提取音频...")
            
            # 检查ffmpeg
            if not self.check_ffmpeg():
                return False, "ffmpeg未安装或不可用，请先安装ffmpeg", None
            
            # 设置输出路径
            if output_path is None:
                # 使用临时文件
                temp_dir = tempfile.gettempdir()
                base_name = Path(video_path).stem
                output_path = os.path.join(temp_dir, f"{base_name}_audio.wav")
            
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            
            # 使用ffmpeg提取音频
            cmd = [
                'ffmpeg',
                '-i', video_path,  # 输入文件
                '-vn',  # 不包含视频
                '-acodec', 'pcm_s16le',  # 音频编码
                '-ar', '16000',  # 采样率16kHz（Whisper推荐）
                '-ac', '1',  # 单声道
                '-y',  # 覆盖输出文件
                output_path
            ]
            
            # Windows下需要处理编码问题
            result = subprocess.run(
                cmd,
                capture_output=True,
                timeout=300  # 5分钟超时
            )
            
            if result.returncode != 0:
                # 尝试解码错误信息
                try:
                    error_msg = result.stderr.decode('utf-8')
                except UnicodeDecodeError:
                    try:
                        error_msg = result.stderr.decode('gbk')
                    except UnicodeDecodeError:
                        error_msg = result.stderr.decode('latin-1', errors='ignore')
                
                error_msg = f"音频提取失败: {error_msg}"
                logger.error(error_msg)
                return False, error_msg, None
            
            if progress_callback:
                progress_callback("音频提取完成")
            
            logger.info(f"音频已提取到: {output_path}")
            return True, "音频提取成功", output_path
        
        except subprocess.TimeoutExpired:
            return False, "音频提取超时", None
        except Exception as e:
            logger.error(f"音频提取失败: {str(e)}")
            return False, f"音频提取失败: {str(e)}", None
    
    def transcribe(self, audio_path: str, language: Optional[str] = None,
                   task: str = "transcribe", 
                   progress_callback=None) -> Tuple[bool, str, Optional[Dict]]:
        """
        转写音频文件
        
        Args:
            audio_path: 音频文件路径
            language: 语言代码（如'zh', 'en'），None为自动检测
            task: 任务类型 ('transcribe' 或 'translate')
            progress_callback: 进度回调函数
        
        Returns:
            (success, message, result): 成功状态、消息和转写结果
        """
        try:
            if self.model is None:
                return False, "模型未加载，请先调用load_model", None
            
            if not os.path.exists(audio_path):
                return False, f"文件不存在: {audio_path}", None
            
            if progress_callback:
                progress_callback("正在转写音频...")
            
            # 使用faster-whisper进行转写
            # 语言映射：将UI语言选项转换为faster-whisper语言代码
            lang_map = {
                '自动': None,
                '中文': 'zh',  # 简体中文
                '英文': 'en',
                '日文': 'ja'
            }
            
            # 转换语言代码
            whisper_lang = lang_map.get(language, language)
            
            segments, info = self.model.transcribe(
                audio_path,
                language=whisper_lang,
                task=task,
                beam_size=5,
                vad_filter=True,  # 使用VAD过滤静音
                vad_parameters={
                    "min_silence_duration_ms": 500,
                    "speech_pad_ms": 200
                }
            )
            
            # 收集转写结果
            transcript_segments = []
            full_text = []
            
            for segment in segments:
                text = segment.text.strip()
                
                # 繁简转换（如果是中文）
                if self.opencc and info.language == 'zh':
                    text = self.opencc.convert(text)
                
                segment_data = {
                    'start': segment.start,
                    'end': segment.end,
                    'text': text
                }
                transcript_segments.append(segment_data)
                full_text.append(text)
                
                # 进度回调
                if progress_callback:
                    progress_callback(f"转写进度: {segment.end:.1f}秒")
            
            # 合并文本
            full_text_str = ' '.join(full_text)
            
            # 再次进行繁简转换（确保完整文本也是简体）
            if self.opencc and info.language == 'zh':
                full_text_str = self.opencc.convert(full_text_str)
            
            result = {
                'segments': transcript_segments,
                'text': full_text_str,
                'language': info.language,
                'language_probability': info.language_probability,
                'duration': info.duration
            }
            
            if progress_callback:
                lang_name = '简体中文' if info.language == 'zh' else info.language
                progress_callback(f"转写完成，检测语言: {lang_name} ({info.language_probability:.2%})")
            
            logger.info(f"转写完成，语言: {info.language}, 时长: {info.duration:.1f}秒")
            return True, "转写成功", result
        
        except Exception as e:
            logger.error(f"转写失败: {str(e)}")
            return False, f"转写失败: {str(e)}", None
    
    def save_result(self, result: Dict, output_path: str, 
                    format_type: str = 'txt',
                    progress_callback=None) -> Tuple[bool, str]:
        """
        保存转写结果
        
        Args:
            result: 转写结果
            output_path: 输出文件路径
            format_type: 输出格式 ('txt' 或 'srt')
            progress_callback: 进度回调函数
        
        Returns:
            (success, message): 成功状态和消息
        """
        try:
            if progress_callback:
                progress_callback(f"正在保存结果 ({format_type})...")
            
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            
            if format_type == 'txt':
                # 保存纯文本
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(result['text'])
            
            elif format_type == 'srt':
                # 保存SRT字幕格式
                with open(output_path, 'w', encoding='utf-8') as f:
                    for i, segment in enumerate(result['segments'], 1):
                        # SRT格式: 序号、时间轴、文本
                        start_time = self._format_srt_time(segment['start'])
                        end_time = self._format_srt_time(segment['end'])
                        f.write(f"{i}\n")
                        f.write(f"{start_time} --> {end_time}\n")
                        f.write(f"{segment['text']}\n\n")
            
            else:
                return False, f"不支持的输出格式: {format_type}"
            
            if progress_callback:
                progress_callback(f"结果已保存: {output_path}")
            
            logger.info(f"结果已保存到: {output_path}")
            return True, f"保存成功: {output_path}"
        
        except Exception as e:
            logger.error(f"保存失败: {str(e)}")
            return False, f"保存失败: {str(e)}"
    
    @staticmethod
    def _format_srt_time(seconds: float) -> str:
        """将秒数转换为SRT时间格式 (HH:MM:SS,mmm)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def process_file(self, input_path: str, output_dir: Optional[str] = None,
                     model_size: str = 'base', use_gpu: bool = True,
                     language: Optional[str] = None,
                     output_format: str = 'txt',
                     progress_callback=None) -> Tuple[bool, str, List[str]]:
        """
        处理单个文件（完整流程）
        
        Args:
            input_path: 输入文件路径
            output_dir: 输出目录（None则输出到输入文件同目录）
            model_size: 模型大小
            use_gpu: 是否使用GPU
            language: 语言代码
            output_format: 输出格式 ('txt', 'srt', 'both')
            progress_callback: 进度回调函数
        
        Returns:
            (success, message, output_files): 成功状态、消息和输出文件列表
        """
        output_files = []
        temp_audio_path = None
        start_time = time.time()  # 记录开始时间
        
        try:
            # 1. 检查文件
            if not os.path.exists(input_path):
                return False, f"文件不存在: {input_path}", []
            
            if not self.is_supported_file(input_path):
                return False, f"不支持的文件格式: {Path(input_path).suffix}", []
            
            # 2. 加载模型
            if self.model is None or self.model_size != model_size:
                success, msg = self.load_model(model_size, use_gpu, progress_callback)
                if not success:
                    return False, msg, []
            
            # 3. 提取音频（如果是视频文件）
            audio_path = input_path
            if self.is_video_file(input_path):
                if progress_callback:
                    progress_callback("检测到视频文件，正在提取音频...")
                
                success, msg, temp_audio_path = self.extract_audio(
                    input_path, progress_callback=progress_callback
                )
                if not success:
                    return False, msg, []
                audio_path = temp_audio_path
            
            # 4. 转写音频
            success, msg, result = self.transcribe(
                audio_path, language=language,
                progress_callback=progress_callback
            )
            if not success:
                return False, msg, []
            
            # 5. 确定输出目录
            if output_dir is None:
                output_dir = os.path.dirname(input_path)
            else:
                os.makedirs(output_dir, exist_ok=True)
            
            # 6. 保存结果
            base_name = Path(input_path).stem
            
            if output_format in ['txt', 'both']:
                txt_path = os.path.join(output_dir, f"{base_name}.txt")
                success, msg = self.save_result(result, txt_path, 'txt', progress_callback)
                if success:
                    output_files.append(txt_path)
            
            if output_format in ['srt', 'both']:
                srt_path = os.path.join(output_dir, f"{base_name}.srt")
                success, msg = self.save_result(result, srt_path, 'srt', progress_callback)
                if success:
                    output_files.append(srt_path)
            
            # 计算耗时
            elapsed_time = time.time() - start_time
            if progress_callback:
                progress_callback(f"✅ 处理完成，耗时: {elapsed_time:.2f}秒")
            
            return True, f"处理完成，耗时: {elapsed_time:.2f}秒", output_files
        
        except Exception as e:
            logger.error(f"处理文件失败: {str(e)}")
            return False, f"处理失败: {str(e)}", []
        
        finally:
            # 清理临时音频文件
            if temp_audio_path and os.path.exists(temp_audio_path):
                try:
                    os.remove(temp_audio_path)
                    logger.info(f"已清理临时文件: {temp_audio_path}")
                except Exception:
                    pass
    
    def process_directory(self, input_dir: str, output_dir: Optional[str] = None,
                          model_size: str = 'base', use_gpu: bool = True,
                          language: Optional[str] = None,
                          output_format: str = 'txt',
                          progress_callback=None,
                          file_progress_callback=None) -> Tuple[bool, str, List[str]]:
        """
        批量处理目录下的所有支持文件
        
        Args:
            input_dir: 输入目录
            output_dir: 输出目录
            model_size: 模型大小
            use_gpu: 是否使用GPU
            language: 语言代码
            output_format: 输出格式
            progress_callback: 总进度回调
            file_progress_callback: 单文件进度回调
        
        Returns:
            (success, message, output_files): 成功状态、消息和所有输出文件列表
        """
        start_time = time.time()  # 记录开始时间
        
        try:
            if not os.path.exists(input_dir):
                return False, f"目录不存在: {input_dir}", []
            
            # 查找所有支持的文件
            supported_files = []
            for file_name in os.listdir(input_dir):
                file_path = os.path.join(input_dir, file_name)
                if os.path.isfile(file_path) and self.is_supported_file(file_path):
                    supported_files.append(file_path)
            
            if not supported_files:
                return False, f"目录中没有找到支持的文件", []
            
            if progress_callback:
                progress_callback(f"找到 {len(supported_files)} 个文件待处理")
            
            all_output_files = []
            failed_files = []
            
            # 处理每个文件
            for i, file_path in enumerate(supported_files, 1):
                if progress_callback:
                    progress_callback(f"处理文件 {i}/{len(supported_files)}: {Path(file_path).name}")
                
                success, msg, output_files = self.process_file(
                    file_path, output_dir, model_size, use_gpu,
                    language, output_format, file_progress_callback
                )
                
                if success:
                    all_output_files.extend(output_files)
                else:
                    failed_files.append((file_path, msg))
                    if progress_callback:
                        progress_callback(f"失败: {Path(file_path).name} - {msg}")
            
            # 汇总结果
            summary = f"处理完成: 成功 {len(supported_files) - len(failed_files)}/{len(supported_files)}"
            if failed_files:
                summary += f", 失败 {len(failed_files)} 个"
            
            # 计算耗时
            elapsed_time = time.time() - start_time
            summary += f", 耗时: {elapsed_time:.2f}秒"
            
            if progress_callback:
                progress_callback(f"✅ {summary}")
            
            return True, summary, all_output_files
        
        except Exception as e:
            logger.error(f"批量处理失败: {str(e)}")
            return False, f"批量处理失败: {str(e)}", []
