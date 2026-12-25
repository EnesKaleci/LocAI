# Üçüncü taraf bileşenleri · Third-party notices

LocAI'ın MIT lisansı yalnızca özgün proje kodunu kapsar. Aşağıdaki bileşenlerin ayrı koşulları vardır. Tam paketin ticari kullanım haklarını ayrıca kontrol et.

The MIT license for LocAI does not relicense any of these components. Check the original terms before using the complete bundle commercially.

- [Qwen3 8B](https://huggingface.co/Qwen/Qwen3-8B-GGUF) and [Qwen2.5 Coder 7B Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF) · Alibaba Qwen, Apache 2.0.
- [DeepSeek R1 Distill Qwen 7B](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B) · DeepSeek MIT, derived from Qwen. [GGUF quantization by bartowski](https://huggingface.co/bartowski/DeepSeek-R1-Distill-Qwen-7B-GGUF).
- [llama.cpp b13700](https://github.com/ggml-org/llama.cpp/releases/tag/b13700), [whisper.cpp b5907](https://github.com/ggml-org/whisper.cpp/releases/tag/b5907), [Whisper weights](https://github.com/openai/whisper) · MIT. See docs/licenses.
- [NVIDIA CUDA runtime and cuBLAS](https://docs.nvidia.com/cuda/eula/index.html) · NVIDIA terms. NVIDIA drivers are provided separately.
- [Piper 1.9.2](https://pypi.org/project/piper-tts/1.9.2/) · GPL-3.0-or-later. [Source archive](https://files.pythonhosted.org/packages/00/f2/633a801ee423c0d8c37f7e18ef9499c1b4fd86bd17e67bcfd4c4801a69e4/piper_tts-1.9.2.tar.gz). Package notices are in the Python distribution metadata.
- [Piper Turkish DFKI](https://huggingface.co/rhasspy/piper-voices/blob/main/tr/tr_TR/dfki/medium/MODEL_CARD) · [DFKI open Turkish data](https://github.com/marytts/dfki-ot-data/) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Original voice and model card included unchanged for personal, non-commercial use.
- Python, Node.js, installed Python and npm dependencies retain their respective notices. See runtime/py/LICENSE.txt, docs/licenses, requirements.lock and frontend/package-lock.json. Lucide, Manrope, DOMPurify and Marked notices are in frontend/public.

- [Qwen3-VL 2B Instruct GGUF](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct-GGUF) · Qwen, Apache 2.0. Original Q8_0 weights and projector split for transport. See docs/vision.json.

## Image studio · M16

The Stable Diffusion v1.5 FP16 checkpoint is distributed under [CreativeML Open RAIL-M](docs/licenses/CreativeML-OpenRAIL-M.txt). Its use is expressly subject to that license, including all use restrictions in Attachment A. Those restrictions also apply to downstream users and must accompany redistribution. The LocAI MIT license does not cover the model. [Checkpoint source](https://huggingface.co/Comfy-Org/stable-diffusion-v1-5-archive).

[stable-diffusion.cpp Vulkan build](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1307-0a45f1e) is distributed with its [MIT license](docs/licenses/stable-diffusion-cpp.txt) and bundled component notices. Files are split for transport and reassembled without changing their contents. Hashes are listed in docs/image-model.json.

## KaTeX 0.19.2

Offline math rendering and fonts / Çevrimdışı formül gösterimi ve yazı tipleri. [KaTeX](https://github.com/KaTeX/KaTeX) · [MIT](frontend/public/math/LICENSE)
