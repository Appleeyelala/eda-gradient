module top ( a, b, c, d, e, f, y );
  input a, b, c, d, e, f;
  output y;
  wire n1, n2, n3, n4, n5;
  assign n1 = a & b;
  assign n2 = n1 & c;
  assign n3 = n1 & d;
  assign n4 = n2 & e;
  assign n5 = n3 & f;
  assign y = n4 | n5;
endmodule
