package com.vrgames.deepsea.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * v0.8.0 (the user, 2026-11-30: 「在第一关的舱内模式，曾经看到过两条蝠鲼，但事实上小水缸里只有 1 条……要保持用户在舱内模式所
 * 看到的场景，跟小水缸里是一致的」): what is seen from the cabin is the dive's own sea — the same things, the same number —
 * and nothing else swims past.
 */
class CabinSeaTest {
    private val openSea = File("src/main/java/com/vrgames/deepsea/render/OpenSea.kt").readText()
    private val stage = File("src/main/java/com/vrgames/deepsea/content/DeepStage.kt").readText()

    @Test
    fun noAnimalSwimsPastThatIsNotInTheTank() {
        assertFalse("the passing visitors are off", CabinDecor.VISITORS)
        // Both places that made them are behind that switch.
        assertTrue(openSea.contains("if (com.vrgames.deepsea.core.CabinDecor.VISITORS) buildVisitors()"))
        assertTrue(openSea.contains("if (com.vrgames.deepsea.core.CabinDecor.VISITORS) visit(dt, eyeY, depth)"))
        assertEquals("no other call makes or moves a visitor", 2, Regex("""(?<![A-Za-z.])(buildVisitors\(\)|visit\(dt, eyeY, depth\))""").findAll(openSea).count { m -> !openSea.substring(maxOf(0, m.range.first - 12), m.range.first).contains("fun ") })
    }

    @Test
    fun theCabinsSeaIsTheTanksOwnGrownLarge() {
        // One sea view (the tank's), scaled and placed ahead of the cabin: its things are the dive's things.
        assertTrue(stage.contains("machine?.transform()?.setScaleVector(Vector3(s))"))
        assertTrue(stage.contains("seat.machine = v.root"))
    }

    @Test
    fun levelOneHasOneMantaAndSoHasTheCabin() {
        val d = Dive(Stages.byId("a1"))
        assertEquals("one manta in the dive (the tank and the cabin both draw the dive)", 1, d.things.count { it.sp.id == "manta" })
        for (s in Stages.ALL) {
            val dive = Dive(s)
            for (id in listOf("manta", "turtle", "squid", "angler")) assertTrue("${s.id}: at most one $id", dive.things.count { it.sp.id == id } <= 1)
        }
    }
}
