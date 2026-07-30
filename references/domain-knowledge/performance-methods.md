# Game Editor Performance Optimization — Domain Knowledge

## Core Performance Methods

### 1. Profiling Methodology

**Tools:**
- Unity Profiler, Unreal Insights, Godot Profiler
- External: RenderDoc, Tracy, Intel VTune

**Process:**
1. Capture representative session (5-10 minutes typical workflow)
2. Identify top CPU bottlenecks by frame time
3. Check memory allocations and GC pauses
4. Analyze render pipeline and draw calls
5. Review asset loading and streaming

**Key Metrics:**
- Frame time: Target 16.6ms (60fps) or 33.3ms (30fps)
- Draw calls: <1000 for mobile, <3000 for desktop
- Memory: Monitor for spikes and leaks
- Garbage Collection: <1ms per frame for smooth editing

### 2. Asset Pipeline Optimization

**Import Settings:**
- Compress textures appropriately (ASTC for mobile, BC7 for desktop)
- Disable unnecessary mesh compression
- Set appropriate import scale
- Configure audio compression per platform

**Strategies:**
- Enable asset database caching
- Use incremental import
- Parallelize imports where possible
- Cache frequently used assets

**Build Optimization:**
- Enable incremental building
- Use addressable asset bundles
- Implement asset garbage collection
- Optimize script reload times

### 3. Large Project Organization

**Directory Structure:**
```
Assets/
├── Art/ (3D models, sprites, textures)
├── Audio/ (music, SFX, voice)
├── Code/ (scripts, shaders)
├── Design/ (prefabs, data)
└── Resources/ (runtime-loaded assets)
```

**Best Practices:**
- Limit assets per folder (<1000 recommended)
- Use consistent naming conventions
- Implement asset labels and tags
- Separate platform-specific content
- Use scene/subscene splitting for large worlds

### 4. Hardware Optimization

**Minimum for Large Projects:**
- CPU: 8+ cores (16+ recommended)
- RAM: 32GB minimum, 64GB recommended for AAA
- Storage: NVMe SSD critical for asset operations
- GPU: Dedicated card with 4+GB VRAM

**Editor Configuration:**
- Disable unnecessary editor features
- Adjust quality settings for preview
- Configure memory allocation
- Enable hardware acceleration where available

### 5. UI Performance

**Optimization Techniques:**
- Reduce layout rebuilds
- Use canvas batching
- Implement object pooling for UI elements
- Avoid complex animations in editor UI
- Cache layout calculations

**Redraw Reduction:**
- Use dirty flags for update detection
- Throttle non-critical updates
- Implement virtual scrolling for large lists
- Use sprite atlases for UI graphics

### 6. Caching Strategies

**Asset Cache:**
- Enable asset cache in preferences
- Set appropriate cache size (10-50GB)
- Periodic cache validation
- Cache warming before critical work

**Script Cache:**
- Enable assembly compilation caching
- Use precompiled assemblies
- Configure script recompile policy
- Cache editor state between sessions

## Common Bottlenecks

### Import Pipeline
- Large textures without compression
- Excessive mesh polygons
- Inefficient audio formats
- Missing cache configuration

### Script Execution
- Expensive operations in Update()
- Poor algorithmic complexity
- Excessive allocations
- Inefficient data structures

### Rendering
- Too many draw calls
- Overdraw issues
- Expensive shaders
- Poor culling configuration

### Memory
- Asset leaks (references not released)
- Texture memory explosion
- Inefficient asset formats
- Memory fragmentation

## Performance Budgets

### Mobile Projects
- Frame time: 33ms (30fps) target
- Draw calls: <300
- Texture memory: <256MB
- Geometry: <50k vertices per frame

### Desktop Projects
- Frame time: 16.6ms (60fps) target
- Draw calls: <3000
- Texture memory: <2GB
- Geometry: <500k vertices per frame

### AAA Projects
- Frame time: 16.6ms or better
- Draw calls: <10000 with optimization
- Texture memory: <8GB with streaming
- Geometry: <2M vertices with LODs
