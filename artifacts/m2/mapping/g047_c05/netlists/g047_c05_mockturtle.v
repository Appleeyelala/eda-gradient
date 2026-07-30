module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 , n17 , n18 ;
  INVx1_ASAP7_75t_R   g00( .A (x5), .Y (n12) );
  AND2x2_ASAP7_75t_R  g01( .A (n12), .B (x4), .Y (n16) );
  INVx1_ASAP7_75t_R   g02( .A (x7), .Y (n13) );
  AND2x2_ASAP7_75t_R  g03( .A (n13), .B (x6), .Y (n17) );
  AND2x2_ASAP7_75t_R  g04( .A (n16), .B (n17), .Y (n18) );
  INVx1_ASAP7_75t_R   g05( .A (x2), .Y (n11) );
  NAND2x1_ASAP7_75t_R g06( .A (x3), .B (n11), .Y (n14) );
  INVx1_ASAP7_75t_R   g07( .A (x0), .Y (n10) );
  OA21x2_ASAP7_75t_R  g08( .A1 (n14), .A2 (x1), .B (n10), .Y (n15) );
  AO21x1_ASAP7_75t_R  g09( .A1 (n18), .A2 (x0), .B (n15), .Y (y0) );
endmodule
