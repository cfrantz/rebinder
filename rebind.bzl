load("@rules_python//python:py_binary.bzl", "py_binary")
load("@rules_rust//rust:defs.bzl", "rust_library")

def rebind_rust_library(name, config, input_header, visibility = None):
    """Generates Rust bindings for a C/C++ header and builds them as a library.
    
    Args:
        name: Name of the resulting rust_library.
        config: The rebind YAML configuration file.
        input_header: The C/C++ header file to parse.
        visibility: Target visibility.
    """
    gen_name = name + "_gen"
    out_file = name + ".rs"

    native.genrule(
        name = gen_name,
        srcs = [config, input_header],
        outs = [out_file],
        cmd = "$(location //:rebind) --config $(location %s) --lang rust --out $@ $(location %s)" % (config, input_header),
        tools = ["//:rebind"],
    )

    rust_library(
        name = name,
        srcs = [out_file],
        visibility = visibility,
    )
