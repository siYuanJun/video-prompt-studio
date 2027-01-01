# 音画拆分流水线
模式可选项：音画同出 / 音画拆分（用户选）
拆分流程：1视频去原声留画面 2按台词表逐句音频模型配音(CosyVoice方言/GPT-SoVITS克隆,需GPU) 3FFmpeg按时间戳对齐合成+字幕
本机无GPU，CosyVoice需云GPU或第三方API；FFmpeg合成已可用。
