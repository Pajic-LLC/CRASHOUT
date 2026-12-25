# macOS consumer build toolchain

CRASHOUT’s First Block uses authored HLSL. A real macOS cook needs both DXC and the Apple Metal Shader Converter before building the game. The ordinary GitHub-hosted macOS image does not supply those tools for this workflow. The preflight fails before the build if either is missing or cannot produce a valid output container; it does not replace the build, save/restart checks or the platform acceptance gate.

Provision DXC from [Microsoft’s source](https://github.com/microsoft/DirectXShaderCompiler) and the converter from [Apple Developer](https://developer.apple.com/metal/shader-converter/) on an authorized build environment. Put them on PATH or set the absolute paths with `VICE_DXC` and `VICE_METAL_SHADER_CONVERTER`. The Apple converter is a separate package, not Xcode’s `metal` command. Use the official distributor; do not commit or mirror its installer here. Known working compiler pairing for a neutral local Shader Model 6.6 probe: DXC at `01b62ad47db7dee3dd33f90e7339cf9e860b3f93` with Apple Metal Shader Converter 4.0.3 on Apple Silicon. This is not a native game validation result.

```sh
python3 tools/verify_macos_shaders.py
python3 tools/bootstrap.py --directory /path/to/dedicated-dependency \
  --dxc "$VICE_DXC" --metal-shader-converter "$VICE_METAL_SHADER_CONVERTER"
```

When using the explicit variables, keep them set for the game smoke and normal build as well. Do not treat a compiler probe, an absent job or a canceled run as consumer validation.

The reviewed preflight compiles actual SM 6.6 vertex and fragment DXIL, validates DXIL containers and converter reflection, and uses the normal engine converter flags and exact tool hashes. It cannot substitute for the real cook. The versioned consumer candidate also requires both native CTest fixtures against the locked SDK, the complete existing save/restart smoke and ordinary game build. No unauthenticated receipt or skipped job counts as native qualification. Do not register an owner Mac with a public pull-request runner.
