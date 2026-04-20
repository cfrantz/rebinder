// main.rs - Example using generated math bindings

use libc_math_rust::{sin, cos, PI};

fn main() {
    let x = PI / 4.0;
    
    // In Rust, we need to wrap calls to extern "C" functions in 'unsafe' blocks.
    unsafe {
        let s = sin(x);
        let c = cos(x);
        
        println!("sin(PI/4) = {:.10}", s);
        println!("cos(PI/4) = {:.10}", c);
        
        let diff = (s * s + c * c - 1.0).abs();
        println!("sin^2 + cos^2 - 1 = {:.10}", diff);
        
        if diff < 1e-10 {
            println!("Identity holds!");
        } else {
            println!("Identity failed!");
        }
    }
}
