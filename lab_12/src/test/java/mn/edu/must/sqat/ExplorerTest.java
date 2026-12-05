package mn.edu.must.sqat;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import mn.edu.must.sqat.GumballMachine.State;
import org.junit.jupiter.api.Test;

class ExplorerTest {

    static final String[] EVENTS = {"insertCoin", "ejectCoin", "turnCrank", "refill(2)"};
    static final int[] INITIAL_GUMBALLS = {0, 1, 3};
    static final int MAX_DEPTH = 5;

    static void apply(GumballMachine m, int e) {
        switch (e) {
            case 0 -> m.insertCoin();
            case 1 -> m.ejectCoin();
            case 2 -> m.turnCrank();
            case 3 -> m.refill(2);
            default -> throw new IllegalArgumentException("event " + e);
        }
    }

    static List<String> violatedInvariants(GumballMachine m) {
        List<String> v = new ArrayList<>();
        if (!(m.getGumballs() >= 0)) v.add("I1 (gumballs >= 0)");
        if ((m.getState() == State.SOLD_OUT) != (m.getGumballs() == 0)) v.add("I2 (SOLD_OUT <=> gumballs == 0)");
        if (m.hasCoin() != (m.getState() == State.READY)) v.add("I3 (hasCoin <=> state == READY)");
        return v;
    }

    static int[] sequence(long index, int depth) {
        int[] seq = new int[depth];
        for (int i = depth - 1; i >= 0; i--) {
            seq[i] = (int) (index % EVENTS.length);
            index /= EVENTS.length;
        }
        return seq;
    }

    static String describe(int[] seq) {
        List<String> names = new ArrayList<>();
        for (int e : seq) names.add(EVENTS[e]);
        return "[" + String.join(", ", names) + "]";
    }

    @Test
    void allSequencesUpToDepth5_satisfyInvariants() {
        long checked = 0, checkedNonEmpty = 0, violations = 0;
        String shortest = null;

        for (int depth = 0; depth <= MAX_DEPTH; depth++) {
            long depthChecked = 0, depthViolations = 0;
            long count = (long) Math.pow(EVENTS.length, depth);
            for (int initial : INITIAL_GUMBALLS) {
                for (long idx = 0; idx < count; idx++) {
                    int[] seq = sequence(idx, depth);
                    GumballMachine m = new GumballMachine(initial);
                    for (int e : seq) apply(m, e);
                    checked++;
                    depthChecked++;
                    if (depth > 0) checkedNonEmpty++;

                    List<String> broken = violatedInvariants(m);
                    if (!broken.isEmpty()) {
                        violations++;
                        depthViolations++;
                        if (shortest == null) {
                            shortest = "эхний бохь = " + initial
                                    + ", дараалал = " + describe(seq) + " (урт " + depth + ")"
                                    + "\n    зөрчсөн инвариант: " + String.join(", ", broken)
                                    + "\n    эцсийн төлөв: state=" + m.getState()
                                    + ", hasCoin=" + m.hasCoin()
                                    + ", gumballs=" + m.getGumballs()
                                    + ", dispensed=" + m.getDispensed();
                        }
                    }
                }
            }
            System.out.printf("[checker] гүн %d: шалгасан %d, зөрчилтэй %d%n", depth, depthChecked, depthViolations);
        }

        System.out.println("[checker] ================================================");
        System.out.println("[checker] Шалгасан дараалал НИЙТ (хоосныг оруулаад): " + checked);
        System.out.println("[checker] Шалгасан дараалал (хоосон дарааллыг тоолохгүй): " + checkedNonEmpty);
        System.out.println("[checker] Зөрчилтэй дараалал: " + violations);
        System.out.println("[checker] Хамгийн богино сөрөг жишээ: "
                + (shortest == null ? "байхгүй (гүн " + MAX_DEPTH + " хүртэл зөрчилгүй)" : "\n    " + shortest));

        assertEquals(0, violations, "Инвариант зөрчигдсөн! Хамгийн богино сөрөг жишээ: " + shortest);
    }
}
