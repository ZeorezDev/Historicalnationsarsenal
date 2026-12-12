package dev.zeorez.historicalnationsarsenal.compat.recruits;

import com.talhanation.recruits.entities.AbstractRecruitEntity;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.registry.HnaSounds;
import dev.zeorez.historicalnationsarsenal.registry.equipment.EquipmentItem;
import dev.zeorez.historicalnationsarsenal.registry.firearm.FirearmItem;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;

/**
 * Soldiers use HNA field equipment from their own backpack, with the same item values as players: a medical pouch when
 * badly hurt, a canteen sip when thirsty (a small top-up of Recruits' own hunger, not a replacement for food), and a
 * cleaning kit on a worn firearm. Items wear out exactly as they do in a player's hands. No flags; checked every 2 s.
 */
final class RecruitFieldCareGoal extends Goal {
    private final AbstractRecruitEntity soldier;
    private long nextCheck;
    private long medicalReadyAt;

    RecruitFieldCareGoal(AbstractRecruitEntity soldier) { this.soldier = soldier; }

    @Override
    public boolean canUse() {
        if (!HnaConfig.RECRUIT_FIELD_CARE.get()) return false;
        long now = soldier.level().getGameTime();
        if (now < nextCheck) return false;
        nextCheck = now + 40;
        return true;
    }

    @Override public boolean canContinueToUse() { return false; }

    @Override
    public void start() {
        long now = soldier.level().getGameTime();
        if (soldier.getHealth() < soldier.getMaxHealth() * 0.5f && now >= medicalReadyAt) {
            ItemStack kit = SoldierInventory.find(soldier, s -> fn(s, "medical_kit"));
            if (!kit.isEmpty()) {
                var g = ((EquipmentItem) kit.getItem()).values();
                soldier.heal((float) g.getDouble("heal", 6));
                int regen = g.getInt("regeneration_ticks", 0);
                if (regen > 0) soldier.addEffect(new MobEffectInstance(MobEffects.REGENERATION, regen, 0));
                medicalReadyAt = now + g.getInt("cooldown", 60);
                wear(kit, false);
                sound(g.getString("sound", "equipment.bandage"));
                return;
            }
        }
        // A soldier carrying a medical pouch treats a badly hurt comrade of the same owner nearby, outside combat.
        if (soldier.getTarget() == null && now >= medicalReadyAt && soldier.getOwnerUUID() != null) {
            ItemStack kit = SoldierInventory.find(soldier, s -> fn(s, "medical_kit"));
            if (!kit.isEmpty()) {
                var hurt = soldier.level().getEntitiesOfClass(AbstractRecruitEntity.class, soldier.getBoundingBox().inflate(6),
                        r -> r != soldier && r.isAlive() && soldier.getOwnerUUID().equals(r.getOwnerUUID()) && r.getHealth() < r.getMaxHealth() * 0.5f);
                if (!hurt.isEmpty()) {
                    var g = ((EquipmentItem) kit.getItem()).values();
                    var patient = hurt.get(0);
                    soldier.getLookControl().setLookAt(patient);
                    patient.heal((float) g.getDouble("heal", 6));
                    int regen = g.getInt("regeneration_ticks", 0);
                    if (regen > 0) patient.addEffect(new MobEffectInstance(MobEffects.REGENERATION, regen, 0));
                    medicalReadyAt = now + g.getInt("cooldown", 60);
                    wear(kit, false);
                    sound(g.getString("sound", "equipment.bandage"));
                    return;
                }
            }
        }
        if (soldier.getHunger() <= 70f) {
            ItemStack canteen = SoldierInventory.find(soldier, s -> fn(s, "canteen") && s.getDamageValue() < s.getMaxDamage() - 1);
            if (!canteen.isEmpty()) {
                soldier.setHunger(Math.min(100f, soldier.getHunger() + 5f * ((EquipmentItem) canteen.getItem()).values().getInt("food", 1)));
                wear(canteen, true);
                return;
            }
        }
        ItemStack gun = soldier.getMainHandItem();
        if (gun.getItem() instanceof FirearmItem && gun.isDamageableItem() && gun.getDamageValue() > gun.getMaxDamage() * 0.3) {
            ItemStack kit = SoldierInventory.find(soldier, s -> fn(s, "toolkit"));
            if (!kit.isEmpty()) {
                var g = ((EquipmentItem) kit.getItem()).values();
                gun.setDamageValue(Math.max(0, gun.getDamageValue() - g.getInt("repair", 100)));
                wear(kit, false);
                sound(g.getString("sound", "equipment.toolkit"));
            }
        }
    }

    private static boolean fn(ItemStack s, String function) {
        return s.getItem() instanceof EquipmentItem e && e.function().equals(function);
    }

    /** One use; canteens keep their last sip so they are refilled, never destroyed (as for players). */
    private void wear(ItemStack s, boolean keepLast) {
        if (!s.isDamageableItem()) { s.shrink(1); return; }
        if (keepLast) { s.setDamageValue(Math.min(s.getMaxDamage() - 1, s.getDamageValue() + 1)); return; }
        s.setDamageValue(s.getDamageValue() + 1);
        if (s.getDamageValue() >= s.getMaxDamage()) s.shrink(1);
        soldier.getInventory().setChanged();
    }

    private void sound(String key) {
        HnaSounds.get(key).ifPresent(e -> soldier.level().playSound(null, soldier.getX(), soldier.getY(), soldier.getZ(), e, SoundSource.NEUTRAL, 0.7f, 1f));
    }
}
