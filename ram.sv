`timescale 1ns/1ps
module ram #(parameter FAULT=0)(input logic clk, we, re, input logic [7:0] addr, din, output logic [7:0] dout, output logic parity_error);
  logic [7:0] mem [0:255];
  logic parity [0:255];
  wire [7:0] index = FAULT==1 ? {1'b0,addr[6:0]} : addr;
  always @(posedge clk) begin
    if (we && FAULT!=2) begin
      mem[index] <= din;
      parity[index] <= ^din;
    end
    if (re) begin
      dout <= FAULT==3 ? mem[index]^8'h01 : mem[index];
      parity_error <= (^mem[index]) ^ parity[index];
    end
  end
endmodule
