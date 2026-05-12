// Appended by Icarus at elaboration to dump waveforms.
module tb_wave_dump;
    initial begin
        if ($test$plusargs("WAVES")) begin
            $dumpfile("dump.vcd");
            $dumpvars(0, tt_um_riscv_top);
        end
    end
endmodule
