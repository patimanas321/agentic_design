# Module 9: MuLan Multimodal Diffusion

## Learning Objectives
- Understand diffusion models and generative AI foundations
- Learn multimodal conditioning (text, images, audio)
- Implement image generation and manipulation pipelines
- Design agents that generate and iterate on content
- Apply diffusion models to agentic workflows
- Optimize generation for quality and speed

## Table of Contents
1. [Diffusion Model Fundamentals](#diffusion-model-fundamentals)
2. [MuLan Architecture](#mulan-architecture)
3. [Multimodal Conditioning](#multimodal-conditioning)
4. [Image Generation Pipelines](#image-generation-pipelines)
5. [Iterative Refinement](#iterative-refinement)
6. [Integration with Agents](#integration-with-agents)
7. [Performance Optimization](#performance-optimization)
8. [Key Takeaways](#key-takeaways)

## Diffusion Model Fundamentals

### How Diffusion Models Work

#### 1. The Forward Process (Noise Addition)
```
Original Image → Add Noise (Step 1) → More Noise (Step 2) → Pure Noise (Step T)
   X₀               X₁                    X₂                    Xₜ
   
Mathematical representation:
Xₜ = √(1 - βₜ) × Xₜ₋₁ + √βₜ × ε

where:
- βₜ is the noise schedule
- ε is random Gaussian noise
```

#### 2. The Reverse Process (Denoising)
```
Pure Noise → Denoise (Step T) → Less Noise (Step T-1) → Clean Image (Step 0)
   Xₜ         Xₜ₋₁              Xₜ₋₂                      X₀
   
Pₜₕₑₜₐ(Xₜ₋₁ | Xₜ) ≈ N(Xₜ₋₁ | μₜ(Xₜ), Σₜ)
```

### Comparison: Diffusion vs. Other Generative Models

```
╔════════════════════════════════════════════════════════╗
║ Model Type  │ Speed │ Quality │ Stability │ Training ║
╠════════════════════════════════════════════════════════╣
║ GAN         │ ★★★★★ │ ★★★★☆ │ ★★☆☆☆  │ ★★★☆☆  ║
║ Diffusion   │ ★★☆☆☆ │ ★★★★★ │ ★★★★★  │ ★★★★☆  ║
║ VAE         │ ★★★★☆ │ ★★★☆☆ │ ★★★★☆  │ ★★★★★  ║
║ Flow-based  │ ★★★☆☆ │ ★★★★☆ │ ★★★★★  │ ★★☆☆☆  ║
╚════════════════════════════════════════════════════════╝
```

## MuLan Architecture

### System Overview
```
┌─────────────────────────────────────────────────────────────┐
│                    MuLan System                              │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌────────────┐  ┌─────────────┐  ┌──────────────┐          │
│  │   Text     │  │   Image     │  │   Audio      │          │
│  │  Encoder   │  │   Encoder   │  │   Encoder    │          │
│  └─────┬──────┘  └──────┬──────┘  └───────┬──────┘          │
│        │                 │                 │                 │
│        └─────────────────┼─────────────────┘                 │
│                          │                                   │
│                    ┌─────▼─────────────┐                    │
│                    │  Conditioning     │                    │
│                    │  Fusion Module    │                    │
│                    │  - Cross Attention│                    │
│                    │  - Feature Concat │                    │
│                    └─────┬─────────────┘                    │
│                          │                                   │
│                    ┌─────▼─────────────┐                    │
│                    │  Diffusion UNet   │                    │
│                    │  - Noise Predictor│                    │
│                    │  - Multi-scale    │                    │
│                    │    Processing     │                    │
│                    └─────┬─────────────┘                    │
│                          │                                   │
│                    ┌─────▼─────────────┐                    │
│                    │  Output Decoder   │                    │
│                    │  - VAE Decoder    │                    │
│                    │  - Super-resolution                    │
│                    └─────┬─────────────┘                    │
│                          │                                   │
│                    ┌─────▼─────────────┐                    │
│                    │  Generated Image  │                    │
│                    └───────────────────┘                    │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Key Components

#### 1. Multimodal Encoder
```python
class MultimodalEncoder:
    """Encode different modalities into unified embedding"""
    
    def __init__(self):
        self.text_encoder = TextEncoder()      # CLIP-ViT
        self.image_encoder = ImageEncoder()    # ResNet/ViT
        self.audio_encoder = AudioEncoder()    # Wav2Vec
        self.projection = torch.nn.Linear(1024, 768)
        
    def encode_text(self, text: str) -> torch.Tensor:
        """Encode text prompt"""
        tokens = self.text_encoder.tokenize(text)
        embeddings = self.text_encoder.forward(tokens)
        return self.projection(embeddings)
        
    def encode_image(self, image: torch.Tensor) -> torch.Tensor:
        """Encode reference image"""
        embeddings = self.image_encoder.forward(image)
        return self.projection(embeddings)
        
    def encode_audio(self, audio: torch.Tensor) -> torch.Tensor:
        """Encode audio description"""
        embeddings = self.audio_encoder.forward(audio)
        return self.projection(embeddings)
        
    def fuse_modalities(self, embeddings: Dict[str, torch.Tensor]) -> torch.Tensor:
        """Combine multiple modality embeddings"""
        # Weighted concatenation
        result = torch.zeros_like(embeddings['text'])
        
        for modality, weight in self.modality_weights.items():
            if modality in embeddings:
                result += weight * embeddings[modality]
                
        return result
```

#### 2. Conditioning Module
```python
class ConditioningModule(torch.nn.Module):
    """Inject conditioning information into UNet"""
    
    def __init__(self, cond_dim: int, channels: int):
        super().__init__()
        
        self.text_proj = torch.nn.Linear(cond_dim, channels)
        self.image_proj = torch.nn.Conv2d(3, channels, kernel_size=1)
        self.style_proj = torch.nn.Linear(cond_dim, channels)
        
        self.cross_attention = CrossAttention(channels, cond_dim)
        
    def forward(self, x: torch.Tensor, conditions: Dict) -> torch.Tensor:
        """
        Apply conditioning to features
        
        Args:
            x: UNet features (B, C, H, W)
            conditions: Dict with 'text', 'image', 'style' embeddings
            
        Returns:
            Conditioned features with same shape
        """
        
        # Apply text conditioning via cross-attention
        if 'text' in conditions:
            x = self.cross_attention(x, conditions['text'])
            
        # Apply image conditioning (inpainting style)
        if 'image' in conditions:
            img_cond = self.image_proj(conditions['image'])
            x = x + img_cond
            
        # Apply style conditioning
        if 'style' in conditions:
            style_cond = self.style_proj(conditions['style'])
            # Reshape and add to feature map
            style_cond = style_cond.view(-1, x.shape[1], 1, 1)
            x = x + style_cond
            
        return x
```

#### 3. Diffusion UNet
```python
class DiffusionUNet(torch.nn.Module):
    """UNet for predicting noise in diffusion"""
    
    def __init__(self, channels: int = 3, cond_dim: int = 768):
        super().__init__()
        
        self.time_embedding = SinusoidalPositionEncoding(128)
        self.cond_embedding = torch.nn.Linear(cond_dim, 128)
        
        # Encoder
        self.enc1 = ResBlock(channels, 64)
        self.down1 = torch.nn.MaxPool2d(2)
        self.enc2 = ResBlock(64, 128)
        self.down2 = torch.nn.MaxPool2d(2)
        
        # Conditioning
        self.conditioning = ConditioningModule(cond_dim, 128)
        
        # Decoder
        self.up2 = torch.nn.Upsample(scale_factor=2)
        self.dec2 = ResBlock(128, 64)
        self.up1 = torch.nn.Upsample(scale_factor=2)
        self.dec1 = ResBlock(64, channels)
        
    def forward(
        self,
        x: torch.Tensor,
        t: torch.Tensor,
        conditions: Dict[str, torch.Tensor]
    ) -> torch.Tensor:
        """
        Predict noise/residual
        
        Args:
            x: Noisy image (B, 3, H, W)
            t: Timestep (B,)
            conditions: Conditioning embeddings
            
        Returns:
            Predicted noise (B, 3, H, W)
        """
        
        # Time conditioning
        time_emb = self.time_embedding(t)
        time_emb = torch.nn.functional.silu(time_emb)
        
        # Encode
        h1 = self.enc1(x) + time_emb.view(-1, 1, 1, 1)
        h1 = torch.nn.functional.relu(h1)
        
        h1_down = self.down1(h1)
        h2 = self.enc2(h1_down) + time_emb.view(-1, 1, 1, 1)
        h2 = torch.nn.functional.relu(h2)
        
        # Apply conditioning
        h2 = self.conditioning(h2, conditions)
        
        # Decode
        h2_up = self.up2(h2)
        d2 = self.dec2(h2_up + h1)
        
        d2_up = self.up1(d2)
        d1 = self.dec1(d2_up)
        
        return d1
```

## Multimodal Conditioning

### Text-to-Image Generation

```python
class TextToImageGenerator:
    """Generate images from text prompts"""
    
    def __init__(self, model: DiffusionUNet):
        self.model = model
        self.text_encoder = TextEncoder()
        self.noise_scheduler = NoiseScheduler(num_steps=50)
        
    async def generate(
        self,
        prompt: str,
        height: int = 512,
        width: int = 512,
        guidance_scale: float = 7.5
    ) -> Image:
        """
        Generate image from text prompt
        
        Args:
            prompt: Text description
            height: Output height
            width: Output width
            guidance_scale: Classifier-free guidance strength
                           (higher = stronger text adherence)
        """
        
        # Encode text
        text_embedding = self.text_encoder.encode(prompt)
        
        # Empty embedding for unconditional guidance
        empty_embedding = self.text_encoder.encode("")
        
        # Initialize noise
        noise = torch.randn(1, 3, height, width)
        
        # Reverse diffusion process
        image = noise
        for step, t in enumerate(reversed(range(len(self.noise_scheduler)))):
            # Conditional prediction
            pred_noise_cond = self.model(
                image,
                t,
                {'text': text_embedding}
            )
            
            # Unconditional prediction (for guidance)
            pred_noise_uncond = self.model(
                image,
                t,
                {'text': empty_embedding}
            )
            
            # Classifier-free guidance
            pred_noise = (
                pred_noise_uncond +
                guidance_scale * (pred_noise_cond - pred_noise_uncond)
            )
            
            # Denoise step
            image = self.noise_scheduler.step(pred_noise, t, image)
            
        return self.decode_image(image)
        
    def decode_image(self, latent: torch.Tensor) -> Image:
        """Decode latent to image space"""
        # VAE decoder would go here
        return Image.fromarray(latent[0].cpu().numpy())
```

### Image-to-Image (Conditioning)

```python
class ImageToImageGenerator:
    """Generate variations of existing images"""
    
    async def generate(
        self,
        reference_image: Image,
        prompt: str = None,
        strength: float = 0.75
    ) -> Image:
        """
        Generate image based on reference
        
        Args:
            reference_image: Image to condition on
            prompt: Optional text guidance
            strength: How much to deviate from reference
                     (0 = identical, 1 = completely new)
        """
        
        # Encode reference image
        image_embedding = self.image_encoder.encode(reference_image)
        
        # Encode text if provided
        text_embedding = None
        if prompt:
            text_embedding = self.text_encoder.encode(prompt)
            
        # Determine where to start in denoising
        start_step = int(len(self.noise_scheduler) * strength)
        
        # Initialize with slightly noisy reference
        image_latent = self.vae_encode(reference_image)
        noise = torch.randn_like(image_latent)
        
        # Add noise according to strength
        image_noisy = self.noise_scheduler.add_noise(
            image_latent,
            noise,
            t=start_step
        )
        
        # Reverse from start_step
        image = image_noisy
        for t in range(start_step, 0, -1):
            conditions = {'image': image_embedding}
            if text_embedding is not None:
                conditions['text'] = text_embedding
                
            pred_noise = self.model(image, t, conditions)
            image = self.noise_scheduler.step(pred_noise, t, image)
            
        return self.decode_image(image)
```

### Style Transfer

```python
class StyleTransfer:
    """Apply style from one image to another"""
    
    async def transfer_style(
        self,
        content_image: Image,
        style_image: Image,
        strength: float = 0.8
    ) -> Image:
        """
        Transfer style from style_image to content_image
        """
        
        # Extract style representation
        style_embedding = self.extract_style(style_image)
        
        # Keep content structure
        content_embedding = self.extract_content(content_image)
        
        # Generate with both conditions
        return await self.generate(
            conditions={
                'content': content_embedding,
                'style': style_embedding
            }
        )
        
    def extract_style(self, image: Image) -> torch.Tensor:
        """Extract style features from Gram matrix"""
        features = self.style_extractor(image)
        
        # Gram matrix captures texture/style
        gram_matrix = torch.mm(
            features,
            features.t()
        ) / features.numel()
        
        return gram_matrix
```

## Image Generation Pipelines

### Pipeline Architecture
```
Input → Validation → Encoding → Diffusion → Decoding → Output
  │          │          │           │          │
  ▼          ▼          ▼           ▼          ▼
Prompt   Check     Text     Forward  VAE     Image
Text    Length   Embedding  Process  Decode
Image            Image
        Tokenize  Fusion

                   ↓ Iterative
            Denoising Loop
            (50-1000 steps)
```

### Production Pipeline

```python
class ImageGenerationPipeline:
    """Complete image generation pipeline"""
    
    def __init__(self):
        self.text_encoder = TextEncoder()
        self.diffusion_model = DiffusionUNet()
        self.vae_decoder = VAEDecoder()
        self.safety_checker = SafetyChecker()
        
    async def generate(
        self,
        prompt: str,
        negative_prompt: str = None,
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        height: int = 512,
        width: int = 512,
        num_images: int = 1
    ) -> List[Image]:
        """
        Generate images with full pipeline
        """
        
        # Validation
        self._validate_input(prompt, height, width)
        
        # Encoding
        text_embeddings = self._encode_prompts(prompt, negative_prompt)
        
        # Generation
        images = []
        for _ in range(num_images):
            latent = await self._diffusion_process(
                text_embeddings,
                height,
                width,
                num_inference_steps,
                guidance_scale
            )
            
            # Decoding
            image = self.vae_decoder.decode(latent)
            
            # Safety check
            if self.safety_checker.is_safe(image):
                images.append(image)
                
        return images
        
    def _encode_prompts(self, prompt: str, negative: str = None):
        """Encode text prompts"""
        
        pos_embedding = self.text_encoder.encode(prompt)
        
        if negative:
            neg_embedding = self.text_encoder.encode(negative)
        else:
            neg_embedding = self.text_encoder.encode("")
            
        return torch.cat([neg_embedding, pos_embedding])
```

## Iterative Refinement

### Multi-Step Refinement

```python
class IterativeRefinement:
    """Refine generated images iteratively"""
    
    async def refine_image(
        self,
        image: Image,
        feedback: str,
        iterations: int = 3
    ) -> Image:
        """
        Iteratively improve image based on feedback
        """
        
        current_image = image
        
        for i in range(iterations):
            # Generate refined version
            refined = await self.image_to_image_generator.generate(
                reference_image=current_image,
                prompt=feedback,
                strength=0.3  # Small changes each iteration
            )
            
            # Evaluate improvement
            quality_score = await self.evaluate_quality(refined, feedback)
            
            if quality_score > self.previous_score:
                current_image = refined
                self.previous_score = quality_score
            else:
                break  # No improvement, stop iterating
                
        return current_image
        
    async def evaluate_quality(self, image: Image, criteria: str) -> float:
        """
        Evaluate if image meets criteria
        Uses CLIP similarity or other metrics
        """
        
        image_embedding = self.image_encoder.encode(image)
        text_embedding = self.text_encoder.encode(criteria)
        
        # Cosine similarity
        similarity = torch.nn.functional.cosine_similarity(
            image_embedding,
            text_embedding
        )
        
        return similarity.item()
```

## Integration with Agents

### Agent-Driven Generation

```python
class GenerativeAgent:
    """Agent that uses diffusion for content creation"""
    
    async def create_visual_content(self, task: str):
        """
        Create visual content to solve task
        
        Process:
        1. Understand task
        2. Generate initial image
        3. Evaluate against task
        4. Refine iteratively
        5. Return final result
        """
        
        # Parse task
        task_analysis = await self.llm.analyze(task)
        
        # Generate initial
        image = await self.generator.generate(
            prompt=task_analysis['description'],
            guidance_scale=task_analysis['guidance']
        )
        
        # Evaluate
        evaluation = await self.evaluate(image, task)
        
        # Refine if needed
        while evaluation['score'] < 0.8 and evaluation['iterations'] < 5:
            image = await self.generator.generate(
                reference_image=image,
                prompt=evaluation['improvements'],
                strength=0.5
            )
            evaluation = await self.evaluate(image, task)
            evaluation['iterations'] += 1
            
        return image
        
    async def evaluate(self, image: Image, task: str) -> Dict:
        """Evaluate if generated image solves task"""
        
        # Visual quality
        quality = await self.quality_detector.score(image)
        
        # Task alignment
        alignment = await self.task_matcher.score(image, task)
        
        # Composite score
        score = 0.6 * quality + 0.4 * alignment
        
        # Identify improvements needed
        improvements = await self.improvement_suggester.suggest(image, task)
        
        return {
            'score': score,
            'quality': quality,
            'alignment': alignment,
            'improvements': improvements,
            'iterations': 0
        }
```

## Performance Optimization

### Latency Reduction Techniques

```python
class OptimizedDiffusion:
    """Optimize for speed"""
    
    # Fewer steps
    async def fast_generate(self, prompt: str):
        """Generate with fewer steps (20 vs 50)"""
        return await self.generator.generate(
            prompt,
            num_inference_steps=20
        )
        
    # Distilled model
    async def use_distilled_model(self, prompt: str):
        """Use knowledge-distilled smaller model"""
        return await self.distilled_generator.generate(prompt)
        
    # Token compression
    async def compress_text_embedding(self, embedding: torch.Tensor):
        """Compress text embedding"""
        return self.compression_model(embedding)
        
    # Latent space generation
    async def generate_in_latent_space(self, prompt: str):
        """Generate directly in latent space (4x faster)"""
        # Skip VAE encoder/decoder bottleneck
        latent = await self._generate_latent(prompt)
        return self.vae_decoder(latent)
```

## Key Takeaways

### Core Concepts
✓ **Diffusion Process**: Iterative denoising from noise to image
✓ **Conditioning**: Guide generation with text, images, or styles
✓ **Classifier-Free Guidance**: Enhance text alignment without separate classifier
✓ **Iterative Refinement**: Improve results through feedback loops
✓ **Multimodal Fusion**: Combine different modality inputs

### Best Practices
1. Use guidance_scale between 7-15 (higher = stronger text adherence)
2. Start with fewer steps (20) for prototyping, then increase
3. Implement safety checks for inappropriate content
4. Cache embeddings to avoid recomputation
5. Use distilled models for latency-sensitive applications
6. Provide negative prompts to avoid common artifacts

### Common Pitfalls
❌ Too high guidance_scale causes artifacts
❌ Insufficient steps for quality
❌ No safety checking
❌ Not validating output
❌ Ignoring model limitations

---

**Module 9 Complete** | MuLan demonstrates multimodal diffusion for generative content creation in agentic systems.
