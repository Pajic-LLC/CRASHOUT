// CLI subset of Apple's metal-shaderconverter used by VICE shader cooking.
// GitHub macOS runners do not ship the official CLI, and the public 1.1
// binary segfaults on VICE's explicit --root-signature conversions.
// This wrapper drives libmetalirconverter 4.0 for that cook path.

#include <metal_irconverter/metal_irconverter.h>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void fail(const char* message) {
    fprintf(stderr, "%s\n", message);
    exit(1);
}

static void fail_error(const char* context, IRError* error) {
    if (error == NULL) {
        fail(context);
    }
    fprintf(stderr, "%s (IRError %u)\n", context, IRErrorGetCode(error));
    IRErrorDestroy(error);
    exit(1);
}

static uint8_t* read_file(const char* path, size_t* size) {
    FILE* file = fopen(path, "rb");
    if (file == NULL) {
        fprintf(stderr, "Could not open %s\n", path);
        exit(1);
    }
    if (fseek(file, 0, SEEK_END) != 0) {
        fail("Could not seek input file");
    }
    const long length = ftell(file);
    if (length < 0) {
        fail("Could not size input file");
    }
    rewind(file);
    uint8_t* bytes = (uint8_t*)malloc((size_t)length);
    if (bytes == NULL) {
        fail("Out of memory reading input file");
    }
    if (fread(bytes, 1, (size_t)length, file) != (size_t)length) {
        fail("Could not read input file");
    }
    fclose(file);
    *size = (size_t)length;
    return bytes;
}

static char* read_text(const char* path) {
    size_t size = 0;
    uint8_t* bytes = read_file(path, &size);
    char* text = (char*)realloc(bytes, size + 1);
    if (text == NULL) {
        fail("Out of memory reading text file");
    }
    text[size] = '\0';
    return text;
}

static void write_text(const char* path, const char* text) {
    FILE* file = fopen(path, "wb");
    if (file == NULL) {
        fprintf(stderr, "Could not write %s\n", path);
        exit(1);
    }
    if (fputs(text, file) < 0) {
        fail("Could not write reflection JSON");
    }
    fclose(file);
}

static int starts_with(const char* value, const char* prefix) {
    return strncmp(value, prefix, strlen(prefix)) == 0;
}

int main(int argc, char** argv) {
    if (argc == 2 && (strcmp(argv[1], "--version") == 0 || strcmp(argv[1], "-v") == 0)) {
        printf("metal-irconverter version: %d.%d.%d (CRASHOUT CI library wrapper)\n",
               IR_VERSION_MAJOR, IR_VERSION_MINOR, IR_VERSION_PATCH);
        return 0;
    }
    if (argc == 2 && (strcmp(argv[1], "--help") == 0 || strcmp(argv[1], "-h") == 0)) {
        puts("usage: metal-shaderconverter <input.dxil> -o <output.metallib> "
             "[--output-reflection-file <path>] [--root-signature <path>] "
             "[--positionInvariance] [--dual-source-blending-support=forceEnabled]");
        return 0;
    }

    const char* input_path = NULL;
    const char* output_path = NULL;
    const char* reflection_path = NULL;
    const char* root_signature_path = NULL;
    const char* entry_point = NULL;
    int position_invariance = 0;
    int dual_source = 0;

    for (int index = 1; index < argc; ++index) {
        const char* arg = argv[index];
        if (strcmp(arg, "-o") == 0 && index + 1 < argc) {
            output_path = argv[++index];
        } else if (strcmp(arg, "--output-reflection-file") == 0 && index + 1 < argc) {
            reflection_path = argv[++index];
        } else if (strcmp(arg, "--root-signature") == 0 && index + 1 < argc) {
            root_signature_path = argv[++index];
        } else if (strcmp(arg, "-E") == 0 && index + 1 < argc) {
            entry_point = argv[++index];
        } else if (strcmp(arg, "--positionInvariance") == 0) {
            position_invariance = 1;
        } else if (strcmp(arg, "--dual-source-blending-support=forceEnabled") == 0) {
            dual_source = 1;
        } else if (starts_with(arg, "--dual-source-blending-support=")) {
            fail("Unsupported dual-source blending mode");
        } else if (arg[0] == '-') {
            fprintf(stderr, "Unsupported metal-shaderconverter argument: %s\n", arg);
            return 1;
        } else if (input_path == NULL) {
            input_path = arg;
        } else {
            fprintf(stderr, "Unexpected argument: %s\n", arg);
            return 1;
        }
    }

    if (input_path == NULL || output_path == NULL) {
        fail("Input DXIL and -o output metallib are required");
    }

    size_t dxil_size = 0;
    uint8_t* dxil_bytes = read_file(input_path, &dxil_size);
    IRObject* dxil = IRObjectCreateFromDXIL(dxil_bytes, dxil_size, IRBytecodeOwnershipCopy);
    free(dxil_bytes);
    if (dxil == NULL) {
        fail("Could not create a DXIL object");
    }

    IRCompiler* compiler = IRCompilerCreate();
    if (compiler == NULL) {
        fail("Could not create Metal IR compiler");
    }
    if (position_invariance) {
        IRCompilerSetCompatibilityFlags(compiler, IRCompatibilityFlagPositionInvariance);
    }
    if (dual_source) {
        IRCompilerSetDualSourceBlendingConfiguration(
            compiler, IRDualSourceBlendingConfigurationForceEnabled);
    }

    IRVersionedRootSignatureDescriptor* descriptor = NULL;
    IRRootSignature* root_signature = NULL;
    if (root_signature_path != NULL) {
        char* json = read_text(root_signature_path);
        descriptor = IRVersionedRootSignatureDescriptorCreateFromJSON(json);
        free(json);
        if (descriptor == NULL) {
            fail("Could not parse Metal root signature JSON");
        }
        IRError* root_error = NULL;
        root_signature = IRRootSignatureCreateFromDescriptor(descriptor, &root_error);
        if (root_signature == NULL) {
            fail_error("Could not create Metal root signature", root_error);
        }
        IRCompilerSetGlobalRootSignature(compiler, root_signature);
    }

    IRError* compile_error = NULL;
    IRObject* metal_ir = IRCompilerAllocCompileAndLink(compiler, entry_point, dxil, &compile_error);
    if (metal_ir == NULL) {
        fail_error("Metal Shader Converter failed", compile_error);
    }

    const IRShaderStage stage = IRObjectGetMetalIRShaderStage(metal_ir);
    if (stage == IRShaderStageInvalid) {
        fail("Converted shader has an invalid stage");
    }
    if (!IRObjectSerialize(output_path, metal_ir, stage)) {
        fail("Could not write metallib");
    }

    if (reflection_path != NULL) {
        IRShaderReflection* reflection = IRShaderReflectionCreate();
        if (reflection == NULL || !IRObjectGetReflection(metal_ir, stage, reflection)) {
            fail("Could not read Metal shader reflection");
        }
        const char* json = IRShaderReflectionCopyJSONString(reflection);
        if (json == NULL) {
            fail("Could not serialize Metal shader reflection");
        }
        write_text(reflection_path, json);
        IRShaderReflectionReleaseString(json);
        IRShaderReflectionDestroy(reflection);
    }

    IRObjectDestroy(metal_ir);
    IRObjectDestroy(dxil);
    if (root_signature != NULL) {
        IRRootSignatureDestroy(root_signature);
    }
    if (descriptor != NULL) {
        IRVersionedRootSignatureDescriptorRelease(descriptor);
    }
    IRCompilerDestroy(compiler);
    return 0;
}
