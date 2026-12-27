# Phi-4-mini Free-Tier Hosting Feasibility Test

## Contributor Information

| Field | Details |
|---|---|
| Name | Musa Uba |
| Registration Number | CST/22/SWE/00846 |
| GitHub Username | musamusauba3-oss |
| Assigned Responsibility | Testing free-tier resource limits and hosting feasibility |
| Project | Lead Qualification Chat |
| Model | `microsoft/Phi-4-mini-instruct` |
| Testing Platform | Google Colab Free |

---

## 1. Introduction

This document presents the results of the free-tier hosting feasibility experiment conducted on Microsoft's Phi-4-mini-instruct model.

The purpose of the experiment was to determine whether the selected open-source language model could be downloaded, loaded, and used for text generation within the resource constraints of a free-tier computing environment.

The experiment focused on hardware availability, model loading, GPU memory consumption, system RAM, storage capacity, and inference performance.

The findings will help the project team evaluate the feasibility of using the selected model for the proposed lead-qualification chatbot.

## 2. Testing Environment

The experiment was conducted using Google Colab Free with an NVIDIA Tesla T4 GPU.

### 2.1 Hardware Specifications

| Resource | Specification |
|---|---|
| Platform | Google Colab Free |
| CPU Architecture | x86_64 |
| Logical CPU Cores | 2 |
| GPU | NVIDIA Tesla T4 |
| Total GPU Memory | 14.56 GB |
| Total System RAM | 12.67 GB |
| Total Disk Space | 112.64 GB |

### 2.2 Software Configuration

| Software | Version / Configuration |
|---|---|
| PyTorch | 2.14.1+cu130 |
| Transformers | 4.49.0 |
| Accelerate | 1.3.0 |
| CUDA | 13.0 |
| Model Precision | FP16 |
| Attention Implementation | Eager |
| Model Loading | `device_map="auto"` |

The model was downloaded from the Hugging Face model repository:

https://huggingface.co/microsoft/Phi-4-mini-instruct

## 3. Testing Methodology

The following experiments were performed.

### Test 1: Hardware Availability

The available computing resources were inspected to establish the hardware capacity of the free-tier environment.

The test confirmed that the NVIDIA Tesla T4 GPU was available and that CUDA was accessible through PyTorch.

### Test 2: Model Download and Loading

The Phi-4-mini-instruct model and its tokenizer were downloaded from Hugging Face.

The model was loaded using the Hugging Face Transformers library with FP16 precision and automatic device mapping.

The test was successful. The model was confirmed to be loaded on the CUDA GPU.

**Result: Successful.**

### Test 3: Basic Inference

A simple question asking the model to explain artificial intelligence was submitted.

The model generated a relevant response successfully, demonstrating that the loaded model could perform text generation.

**Result: Successful.**

### Test 4: Medium-Length Inference

The model was instructed to generate a response with a maximum of 200 new tokens.

Generation time, token throughput, and peak GPU memory allocation were recorded.

**Result: Successful.**

### Test 5: Long-Response Inference

A comprehensive prompt was submitted, requesting an explanation of artificial intelligence covering its history, branches, applications, advantages, disadvantages, ethical concerns, and future possibilities.

The generation limit was set to 1,000 new tokens.

The model generated 723 tokens successfully without a GPU out-of-memory error.

**Result: Successful.**

### Test 6: Storage and System RAM

The system's disk usage and RAM availability were measured after the model download and inference experiments.

The test also confirmed that both the model and tokenizer remained loaded.

**Result: Successful.**

## 4. Experimental Results

### 4.1 Model Loading Results

| Measurement | Result |
|---|---|
| Model downloaded | Yes |
| Model loaded successfully | Yes |
| Tokenizer loaded successfully | Yes |
| Model device | CUDA GPU (`cuda:0`) |
| GPU memory allocated after loading | 7.15 GB |

### 4.2 Inference Performance Results

| Measurement | Medium Test | Long-Response Test |
|---|---:|---:|
| Maximum requested tokens | 200 | 1,000 |
| Actual generated tokens | 200 | 723 |
| Generation time | 12.51 seconds | 36.61 seconds |
| Generation speed | 15.98 tokens/sec | 19.75 tokens/sec |
| Peak GPU memory | 7.18 GB | 7.26 GB |
| Generation successful | Yes | Yes |

The long-response test demonstrated that the model could generate a substantial response while remaining within the available GPU memory.

The measured generation speeds represent individual experimental observations and should not be interpreted as guaranteed performance under all runtime conditions.

### 4.3 Storage Results

The following measurements were recorded after downloading and testing the model.

| Measurement | Result |
|---|---:|
| Total disk space | 112.64 GB |
| Used disk space | 7.41 GB |
| Free disk space | 105.21 GB |

The available disk space was sufficient for the model download and testing process.

### 4.4 System RAM Results

| Measurement | Result |
|---|---:|
| Total system RAM | 12.67 GB |
| Used system RAM | 2.91 GB |
| Available system RAM | 9.43 GB |

The system retained 9.43 GB of available RAM after the experiments.

### 4.5 Model Availability After Testing

| Component | Status |
|---|---|
| Model | Loaded |
| Tokenizer | Loaded |

Both components remained available in the active Colab runtime after the tests.

## 5. Analysis and Findings

The experimental results demonstrate that Phi-4-mini-instruct can successfully run within the computing resources provided by Google Colab Free.

The following findings were established:

1. **Model compatibility:** The selected model was successfully downloaded and loaded using the available free-tier environment.

2. **GPU feasibility:** The highest recorded PyTorch GPU memory allocation was 7.26 GB out of the available 14.56 GB.

3. **RAM feasibility:** The environment retained 9.43 GB of available system RAM after testing.

4. **Storage feasibility:** The model was downloaded and tested successfully, with 105.21 GB of disk space remaining.

5. **Inference capability:** The model successfully generated responses in both medium-length and long-response experiments.

6. **Prototyping suitability:** The results indicate that a free-tier GPU environment can support initial experimentation and demonstration of the selected model.

These results provide evidence that the model is technically capable of running in a free-tier notebook environment.

## 6. Limitations and Considerations

Although the experiment was successful, the following limitations should be considered before selecting a permanent hosting solution.

- Google Colab Free does not guarantee continuous GPU availability.
- Runtime sessions may disconnect or terminate, interrupting model execution.
- The experiment did not establish the maximum continuous runtime.
- Multiple simultaneous users and concurrent inference requests were not tested.
- A persistent API endpoint was not configured or evaluated.
- The experiment did not establish whether the model would fit within the specific free-tier limits of Hugging Face Spaces.
- Inference speed may vary depending on hardware availability, prompt length, generation settings, and runtime conditions.

Consequently, successful execution on Google Colab Free does not automatically establish that the model can be deployed reliably as a continuously available production service.

## 7. Conclusion

The free-tier feasibility experiment was successful.

Microsoft Phi-4-mini-instruct was downloaded, loaded, and tested using Google Colab Free with an NVIDIA Tesla T4 GPU.

The model successfully completed basic, medium-length, and long-response inference tests. The highest recorded PyTorch GPU memory allocation was 7.26 GB, while the system retained 9.43 GB of available RAM and 105.21 GB of free disk space.

The findings indicate that the selected model is technically feasible to run in a free-tier notebook environment for experimentation, prototyping, and initial demonstrations.

However, further testing is required to establish its suitability for persistent hosting, concurrent users, and deployment through Hugging Face Spaces.

**Overall Assessment:** Phi-4-mini-instruct successfully runs within the tested Google Colab Free environment. Free-tier resources are sufficient for initial prototyping, but production hosting feasibility remains subject to further evaluation.

---

## 8. Testing Evidence

Screenshots of the hardware configuration, model loading, inference experiments, GPU memory measurements, and storage/RAM tests have been retained by the contributor and can be provided for verification when required.

## 9. References

1. Microsoft. Phi-4-mini-instruct model repository. https://huggingface.co/microsoft/Phi-4-mini-instruct
2. Hugging Face. Transformers documentation. https://huggingface.co/docs/transformers
3. Google Colab. https://colab.research.google.com/

---

**Prepared by:** Musa Uba  
**Registration Number:** CST/22/SWE/00846  
**GitHub:** musamusauba3-oss  
**Contribution:** Free-tier resource testing and hosting feasibility evaluation.
