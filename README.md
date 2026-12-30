# MiniCPM-o 5.5 on Snapdragon X2 Elite Extreme

An experimental CPU launcher for [MiniCPM-o 5.5](https://huggingface.co/openbmb/MiniCPM-o-5_5) on the ASUS Zenbook A16 with 48 GB of shared memory and ARM64 Linux.

**Status** — The native build, function-calling protocol tests and server health check passed. Full model loading, speech and real-time duplex performance remain unverified.

## Memory estimate

The ten Q4_K_M and media files total 22.97 GiB. Q8 with the same components would take 37.63 GiB. Allow additional memory for context, graphs, repacking, media buffers and backend copies.

## Why the example command needs a change

[OpenBMB](https://huggingface.co/openbmb/MiniCPM-o-5_5) reports 7.58 GiB and 0.88 s P95 on M4 iPad. The [deployment guide](https://github.com/OpenSQZ/MiniCPM-V-CookBook/blob/main/deployment/llama.cpp-omni/minicpmo_5_5_llamacpp_omni.md) targets an M5 Mac and enables LES. The [pinned engine loader](https://github.com/tc-mb/llama.cpp-omni/blob/0f7114f0cbe46ae487f6befe2ccd38afaff20ff2/src/llama-model.cpp#L1289-L1299) rejects a nonzero slot bank when the GGUF lacks les.moe.layout. The engine's own GGUF reader confirmed that key is absent in the [published Q4](https://huggingface.co/openbmb/MiniCPM-o-5_5-gguf/tree/409762fc4236f3ed9b1e32bbcd68522a6ca4817f). Leave both LES flags off. A later LES comparison requires a separately packed file. See [format](https://github.com/tc-mb/llama.cpp-omni/blob/0f7114f0cbe46ae487f6befe2ccd38afaff20ff2/docs/les/les-gguf-format.md).

The first 16 MiB cover the full tensor directory. [GGUF Precision Lab](https://github.com/JLuethe/gguf-precision-lab/blob/main/gguf_lab/headers.py) found 733 tensors, qwen35moe, 40 layers, 256 experts and 8 selected per token. The 120 expert tensors span 18.16 GiB of the 19.71 GiB LLM. Mixed Q4_K and Q6_K weights mean the Qwen4 IQ4_XS kernels and Loyal ternary kernels are not drop-in replacements.

## Run

The launcher uses 12 threads pinned to CPU cores 6–17 on the A16. Adjust the affinity in `x2` for other machines. The initial test used a 16 MiB header sample. The server correctly reported the missing weights during initialization. GCC also warned about recursion in the upstream `fmModulateUtils` wrapper in `token2wav-impl.cpp`. Its effect on speech synthesis is unknown.

Use Bash, GCC, Make, CMake, Git, curl, Python 3, taskset and sha256sum. The patch renames a local variable reserved by C++20 on GCC 16. The launcher pins the engine and weights.

```bash
git clone https://github.com/JLuethe/snapdragon-x2-minicpm-o-5.5.git
cd snapdragon-x2-minicpm-o-5.5
./x2 build
./x2 probe       # 16 MiB header sample
./x2 fetch       # 22.97 GiB, verifies SHA-256, skips BF16 and Q8
./x2 serve       # foreground, loopback only
```

In a second terminal in this directory run `./x2 init`. Check for success and inspect the server log. This requests duplex, vision, audio and CPU speech output with tool calls disabled. The health endpoint only checks the HTTP process. No camera, microphone, web frontend or agent is connected. Stop with Ctrl+C.

## What to measure next

1. Use the [upstream recorded case](https://huggingface.co/openbmb/MiniCPM-o-5_5/tree/main/assets/example_case) to replay one-second units, first audio only, then with frames, then with speech output. Verify the answers and playable speech. Log arrival, decision, first PCM and queue depth separately. Sustained real time needs bounded backlog. Target P95 decision under one second while speaking and verify interruption stops old audio.
2. Start with cores 6–17 from [Qwen4](https://github.com/JLuethe/S16-Qwen4-35B-A3B). Compare 8 and 12 threads under the same recording and thermal conditions. Compare [Möbius](https://github.com/JLuethe/snapdragon-x2-mobius-1-flash) Adreno vision placement only if vision dominates. Test Hexagon prefill separately and include copies and synchronization. Cohere's ASR measurements are useful for audio benchmarking, but replacing the model's audio encoder changes the experiment.
3. Once stable, enable function calling with a mock tool that returns after several seconds. Check that new input is processed during the wait, and that interrupted requests do not execute twice.
