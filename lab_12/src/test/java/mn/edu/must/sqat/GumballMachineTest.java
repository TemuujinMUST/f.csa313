package mn.edu.must.sqat;

import static org.junit.jupiter.api.Assertions.*;

import mn.edu.must.sqat.GumballMachine.State;
import org.junit.jupiter.api.Test;

/**
 * Хэсэг B: шилжилтийн 100% хамралт — шилжилт бүрд НЭГ тест.
 * Тест бүр: тухайн төлөвт хүргэх богино бэлтгэл + event + assert
 * (очих төлөв, буцаах утга, үлдэгдэл/dispensed).
 */
class GumballMachineTest {

    // ---------- Эхлэлийн шилжилтүүд ----------

    @Test // E1: [*] --> IDLE : new GumballMachine(n) [n > 0]
    void init_positiveGumballs_startsInIdle() {
        GumballMachine m = new GumballMachine(3);
        assertEquals(State.IDLE, m.getState());
        assertEquals(3, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // E2: [*] --> SOLD_OUT : new GumballMachine(n) [n == 0]
    void init_zeroGumballs_startsInSoldOut() {
        GumballMachine m = new GumballMachine(0);
        assertEquals(State.SOLD_OUT, m.getState());
        assertEquals(0, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    // ---------- IDLE (4) ----------

    @Test // T1: IDLE --insertCoin--> READY (true)
    void idle_insertCoin_goesToReady() {
        GumballMachine m = new GumballMachine(3);
        assertTrue(m.insertCoin());
        assertEquals(State.READY, m.getState());
        assertEquals(3, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // T2: IDLE --ejectCoin--> IDLE (false)
    void idle_ejectCoin_ignoredStaysIdle() {
        GumballMachine m = new GumballMachine(3);
        assertFalse(m.ejectCoin());
        assertEquals(State.IDLE, m.getState());
        assertEquals(3, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // T3: IDLE --turnCrank--> IDLE (false)
    void idle_turnCrank_ignoredStaysIdle() {
        GumballMachine m = new GumballMachine(3);
        assertFalse(m.turnCrank());
        assertEquals(State.IDLE, m.getState());
        assertEquals(3, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // T4: IDLE --refill(n) [n > 0]--> IDLE (true)
    void idle_refillPositive_staysIdleAddsGumballs() {
        GumballMachine m = new GumballMachine(3);
        assertTrue(m.refill(2));
        assertEquals(State.IDLE, m.getState());
        assertEquals(5, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    // ---------- READY (5) ----------

    @Test // T5: READY --insertCoin--> READY (false, илүү зоос буцаана)
    void ready_insertCoin_ignoredStaysReady() {
        GumballMachine m = new GumballMachine(3);
        m.insertCoin();
        assertFalse(m.insertCoin());
        assertEquals(State.READY, m.getState());
        assertEquals(3, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // T6: READY --ejectCoin--> IDLE (true)
    void ready_ejectCoin_goesToIdle() {
        GumballMachine m = new GumballMachine(3);
        m.insertCoin();
        assertTrue(m.ejectCoin());
        assertEquals(State.IDLE, m.getState());
        assertEquals(3, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // T7: READY --turnCrank [gumballs > 1]--> IDLE (true, бохь гаргана)
    void ready_turnCrank_moreThanOne_dispensesGoesToIdle() {
        GumballMachine m = new GumballMachine(2);
        m.insertCoin();
        assertTrue(m.turnCrank());
        assertEquals(State.IDLE, m.getState());
        assertEquals(1, m.getGumballs());
        assertEquals(1, m.getDispensed());
    }

    @Test // T8: READY --turnCrank [gumballs == 1]--> SOLD_OUT (true, бохь гаргана)
    void ready_turnCrank_lastOne_dispensesGoesToSoldOut() {
        GumballMachine m = new GumballMachine(1);
        m.insertCoin();
        assertTrue(m.turnCrank());
        assertEquals(State.SOLD_OUT, m.getState());
        assertEquals(0, m.getGumballs());
        assertEquals(1, m.getDispensed());
    }

    @Test // T9: READY --refill(n) [n > 0]--> READY (true)
    void ready_refillPositive_staysReadyAddsGumballs() {
        GumballMachine m = new GumballMachine(1);
        m.insertCoin();
        assertTrue(m.refill(2));
        assertEquals(State.READY, m.getState());
        assertEquals(3, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    // ---------- SOLD_OUT (4) ----------

    @Test // T10: SOLD_OUT --insertCoin--> SOLD_OUT (false, зоосыг шууд буцаана)
    void soldOut_insertCoin_ignoredStaysSoldOut() {
        GumballMachine m = new GumballMachine(0);
        assertFalse(m.insertCoin());
        assertEquals(State.SOLD_OUT, m.getState());
        assertEquals(0, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // T11: SOLD_OUT --ejectCoin--> SOLD_OUT (false)
    void soldOut_ejectCoin_ignoredStaysSoldOut() {
        GumballMachine m = new GumballMachine(0);
        assertFalse(m.ejectCoin());
        assertEquals(State.SOLD_OUT, m.getState());
        assertEquals(0, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // T12: SOLD_OUT --turnCrank--> SOLD_OUT (false)
    void soldOut_turnCrank_ignoredStaysSoldOut() {
        GumballMachine m = new GumballMachine(0);
        assertFalse(m.turnCrank());
        assertEquals(State.SOLD_OUT, m.getState());
        assertEquals(0, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    @Test // T13: SOLD_OUT --refill(n) [n > 0]--> IDLE (true)
    void soldOut_refillPositive_goesToIdle() {
        GumballMachine m = new GumballMachine(0);
        assertTrue(m.refill(2));
        assertEquals(State.IDLE, m.getState());
        assertEquals(2, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    // ---------- refill(n <= 0): аль ч төлөвт false, өөрчлөлтгүй ----------

    @Test // R: дурын --refill(n) [n <= 0]--> өөрчлөлтгүй (false)
    void anyState_refillNonPositive_ignored() {
        GumballMachine m = new GumballMachine(3);
        assertFalse(m.refill(0));
        assertFalse(m.refill(-1));
        assertEquals(State.IDLE, m.getState());
        assertEquals(3, m.getGumballs());
        assertEquals(0, m.getDispensed());
    }

    // ---------- Регресс (Хэсэг D): checker-ийн хамгийн богино сөрөг жишээ ----------

    @Test // эхний бохь = 1, [insertCoin, turnCrank] -> SOLD_OUT байхад hasCoin=true (I3 зөрчил)
    void regression_lastGumballSold_coinMustNotRemain_I3() {
        GumballMachine m = new GumballMachine(1);
        m.insertCoin();
        m.turnCrank();
        assertEquals(State.SOLD_OUT, m.getState());
        assertFalse(m.hasCoin(), "I3: SOLD_OUT төлөвт зоос үлдэх ёсгүй (hasCoin <=> state == READY)");
    }
}
