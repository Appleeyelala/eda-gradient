module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 , n17 , n18 ;
  INVx1_ASAP7_75t_R   g00( .A (x1), .Y (n11) );
  INVx1_ASAP7_75t_R   g01( .A (x0), .Y (n10) );
  INVx1_ASAP7_75t_R   g02( .A (x7), .Y (n12) );
  AO21x1_ASAP7_75t_R  g03( .A1 (n12), .A2 (x6), .B (n10), .Y (n13) );
  OA21x2_ASAP7_75t_R  g04( .A1 (n10), .A2 (x5), .B (n13), .Y (n14) );
  OA21x2_ASAP7_75t_R  g05( .A1 (n10), .A2 (x4), .B (n14), .Y (n15) );
  OA21x2_ASAP7_75t_R  g06( .A1 (n10), .A2 (x3), .B (n15), .Y (n16) );
  INVx1_ASAP7_75t_R   g07( .A (n16), .Y (n17) );
  AO21x1_ASAP7_75t_R  g08( .A1 (x0), .A2 (x2), .B (n17), .Y (n18) );
  AO21x1_ASAP7_75t_R  g09( .A1 (x0), .A2 (n11), .B (n18), .Y (y0) );
endmodule
