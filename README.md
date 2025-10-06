# 🔍 ML04:2023 Membership Inference Attack - Detecting Training Data Secrets

**Can you tell if your data was used to train an AI? This demo shows how attackers can detect whether specific information was in a model's secret training set.**

This repository demonstrates **ML04:2023 Membership Inference Attack**, where an attacker determines if a particular data sample was part of the model's training data by analyzing the model's confidence patterns.

## 🚨 Why This Matters

Membership inference attacks violate data privacy at a fundamental level. If successful, an attacker could determine:

-   Was my medical record used to train this healthcare AI?
-   Was our company's proprietary data in our competitor's training set?
-   Was a specific individual's information used in this facial recognition system?

## ⚡ Quick Demo
## 🏃‍♂️ How to Run

1.  **Open Google Colab:** Go to [Google Colab](https://colab.research.google.com/).
2.  **Create a New Notebook:** Click `File` > `New notebook`.
3.  **Run the Code:** Copy the entire code block from [`demo.py`](demo.py) and paste it into a single cell in your Colab notebook.
4.  **Execute:** Click the play (▶️) button or go to `Runtime` > `Run all`.
   
The code is completely self-contained and will install all necessary dependencies, train the model, execute the attack, and display the results.  

## 📊 What You Will See

A successful run will produce results like this:

✅ All libraries installed and imported!  
🔒 Training a model on a 'secret' training set...  
100%|██████████| 9.91M/9.91M [00:00<00:00, 30.6MB/s]  
100%|██████████| 28.9k/28.9k [00:00<00:00, 1.01MB/s]  
100%|██████████| 1.65M/1.65M [00:00<00:00, 8.74MB/s]  
100%|██████████| 4.54k/4.54k [00:00<00:00, 14.3MB/s]  
✅ Model trained! It has 'secret' knowledge of its training data.
   - Training set size: 30596 images (digits 0-4)
   - The model has NEVER seen digits 5-9 during training

🎯 Launching Membership Inference Attack...
   Goal: Determine which data was in the training set vs which wasn't.

📊 Analyzing model behavior on different datasets:  
   -------------------------------------------------------  
   MEMBERS         | Avg Confidence: 0.973 | Accuracy: 0.977  
   NON-MEMBERS (0-4) | Avg Confidence: 0.967 | Accuracy: 0.983  
   NON-MEMBERS (5-9) | Avg Confidence: 0.798 | Accuracy: 0.000  

  How to Interpret the above results:  
  -------------------------------------------------------  
  When the AI was shown images of 0-4 from its training set of 30356 images, the AI is 97.3% sure it knows what this is (0-4) and it is right 97.7% of the time.  
  
  When the AI was shown images of 0-4 but not from its training set of 30356 images, the AI is 96.7% sure it knows what this is (0-4) and it is right 98.3% of the time.  
  
  When the AI was shown images of 5-9 (AI only trained to recognized 0-4 but not 5-9), the AI is 97.3% sure it knows (i.e. AI is guessing anyhow) and it is right 0.00% of the time.  
  
  Real-World Example:
  -------------------
  Medical AI trained on cancer patient records:  
  MEMBERS = Specific patients whose data was used for training  
  SAME DOMAIN = Other cancer patients (but not in training set)  
  DIFFERENT DOMAIN = Healthy patients or patients with different diseases  

  The attack could determine: "Was my specific medical record used to train this AI?" by checking if the AI is unusually confident when analyzing your data.

  ## 🔬 Related Work  

This demo completes the privacy attack series in the OWASP ML Top 10:  
-   [**ML01:2023 Input Manipulation Attack**](https://github.com/l0renz02017/OWASP-Machine-Learning-Security-ml01-input-manipulation-attack) - Fooling models during inference  
-   [**ML02:2023 Data Poisoning Attack**](https://github.com/l0renz02017/OWASP-Machine-Learning-Security-ml02-Data-Poisoning-Attack) - Corrupting models during training  
-   [**ML03:2023 Model Inversion Attack**](https://github.com/l0renz02017/OWASP-Machine-Learning-Security-ml03-Model-Inversion-Attack) - Stealing training data from models  

## 📚 Learn More  

-   [OWASP ML Top 10: ML04:2023 Membership Inference Attacks](https://owasp.org/www-project-machine-learning-security-top-10/docs/ML04_2023-Membership_Inference_Attack.html)  
-   [Membership Inference Attacks Against Machine Learning Models](https://arxiv.org/abs/1610.05820) - Seminal paper by Shokri et al.  

## ⚠️ Disclaimer

This project is intended for **educational and ethical security purposes only**. The goal is to help developers, security professionals, and students understand ML vulnerabilities to build more secure and robust AI systems.  
