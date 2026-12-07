module tt_um_counter (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       ena,

    input  wire [7:0] ui_in,
    input  wire [7:0] uio_in,

    output reg  [7:0] uo_out,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe
);

    // Control signals
    wire en            = ui_in[0];
    wire set           = ui_in[1];
    wire up_down       = ui_in[2];
    wire load_start_lo = ui_in[3];
    wire load_start_hi = ui_in[4];
    wire load_step     = ui_in[5];
    wire [1:0] read_sel = ui_in[7:6];

    // Configuration registers
    reg [15:0] start_value;
    reg [7:0]  step;

    // Counter and status
    reg [15:0] out;
    reg        over_under_flow_out;

    // Extended addition detects overflow beyond bit 15.
    wire [16:0] add_result =
        {1'b0, out} + {9'b0, step};

    // The bidirectional pins are used as inputs.
    assign uio_out = 8'b0;
    assign uio_oe  = 8'b0;

    // Select which byte/status value is visible.
    always @(*) begin
        case (read_sel)
            2'b00: uo_out = out[7:0];
            2'b01: uo_out = out[15:8];
            2'b10: uo_out = {7'b0, over_under_flow_out};
            2'b11: uo_out = step;
            default: uo_out = 8'b0;
        endcase
    end

    // Configuration registers
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            start_value <= 16'b0;
            step        <= 8'b0;
        end else if (ena) begin
            if (load_start_lo)
                start_value[7:0] <= uio_in;

            if (load_start_hi)
                start_value[15:8] <= uio_in;

            if (load_step)
                step <= uio_in;
        end
    end

    // Counter
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            out <= 16'b0;
            over_under_flow_out <= 1'b0;
        end else if (ena) begin
            if (set) begin
                out <= start_value;
                over_under_flow_out <= 1'b0;
            end else if (en) begin
                if (up_down) begin
                    out <= add_result[15:0];
                    over_under_flow_out <= add_result[16];
                end else begin
                    out <= out - {8'b0, step};
                    over_under_flow_out <= (out < {8'b0, step});
                end
            end
        end
    end

endmodule // tt_um_counter
