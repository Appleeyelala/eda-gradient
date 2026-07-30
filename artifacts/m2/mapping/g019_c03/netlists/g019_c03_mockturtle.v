module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 , n17 , n18 ;
  INVx1_ASAP7_75t_R   g00( .A (x0), .Y (n10) );
  INVx1_ASAP7_75t_R   g01( .A (x1), .Y (n11) );
  INVx1_ASAP7_75t_R   g02( .A (x4), .Y (n12) );
  INVx1_ASAP7_75t_R   g03( .A (x5), .Y (n13) );
  OA21x2_ASAP7_75t_R  g04( .A1 (x6), .A2 (x7), .B (n10), .Y (n14) );
  AO21x1_ASAP7_75t_R  g05( .A1 (n10), .A2 (n13), .B (n14), .Y (n15) );
  AO21x1_ASAP7_75t_R  g06( .A1 (n10), .A2 (n12), .B (n15), .Y (n16) );
  AO21x1_ASAP7_75t_R  g07( .A1 (x3), .A2 (n10), .B (n16), .Y (n17) );
  AO21x1_ASAP7_75t_R  g08( .A1 (x2), .A2 (n10), .B (n17), .Y (n18) );
  AO21x1_ASAP7_75t_R  g09( .A1 (n10), .A2 (n11), .B (n18), .Y (y0) );
endmodule
