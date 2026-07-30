module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 , n17 , n18 ;
  INVx1_ASAP7_75t_R   g00( .A (x4), .Y (n11) );
  AND2x2_ASAP7_75t_R  g01( .A (n11), .B (x5), .Y (n16) );
  INVx1_ASAP7_75t_R   g02( .A (x7), .Y (n12) );
  AND2x2_ASAP7_75t_R  g03( .A (n12), .B (x6), .Y (n17) );
  AND2x2_ASAP7_75t_R  g04( .A (n16), .B (n17), .Y (n18) );
  INVx1_ASAP7_75t_R   g05( .A (x0), .Y (n10) );
  AND2x2_ASAP7_75t_R  g06( .A (x1), .B (x2), .Y (n13) );
  AO21x1_ASAP7_75t_R  g07( .A1 (n13), .A2 (x3), .B (n10), .Y (n14) );
  INVx1_ASAP7_75t_R   g08( .A (n14), .Y (n15) );
  AO21x1_ASAP7_75t_R  g09( .A1 (n18), .A2 (n10), .B (n15), .Y (y0) );
endmodule
