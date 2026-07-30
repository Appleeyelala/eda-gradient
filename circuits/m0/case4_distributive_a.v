module top ( a, b, c, y );
  input a, b, c;
  output y;
  wire n1, n2;
  assign n1 = a & b;
  assign n2 = a & c;
  assign y = n1 | n2;
endmodule
