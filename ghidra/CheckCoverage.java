// Print the coverage of an existing offline import. No changes to the database.
//@category WiFi
import ghidra.app.script.GhidraScript;
import java.security.MessageDigest;
import java.util.HexFormat;

public class CheckCoverage extends GhidraScript {
    public void run() throws Exception {
        var mem = currentProgram.getMemory();
        var blocks = mem.getBlocks();
        if (blocks.length != 1 || !blocks[0].isInitialized() ||
            blocks[0].getStart().getOffset() != 0x200000 || blocks[0].getSize() != 1858007)
            throw new IllegalArgumentException("Expected a single, initialized guam TRX at the study base");
        byte[] image = new byte[1858007];
        int n = mem.getBytes(blocks[0].getStart(),image);
        var digest = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(image));
        if (n != image.length || !digest.equals("6fca2cd2b9a45f7360f49c93e966cc21e92b79676fb020ab01db9743f12fe4bd"))
            throw new IllegalArgumentException("File differs from the reference build");
        println("Matched the reference C2 image, SHA-256 " + digest);
        long[] sites = {0x25a180,0x25a188,0x25a1a6,0x312d1e};
        String[] names = {"mask", "index", "bit consumer", "configuration reader"};
        for (int i=0;i<sites.length;i++) {
            var ins = getInstructionAt(toAddr(sites[i]));
            if (ins == null || ins.getFlows().length != 1) {
                println(names[i] + " | no unique instruction flow. Check Thumb disassembly.");
                continue;
            }
            boolean inside = mem.getAllInitializedAddressSet().contains(ins.getFlows()[0]);
            println(names[i] + " | target bytes present in this import = " + inside);
        }
    }
}
