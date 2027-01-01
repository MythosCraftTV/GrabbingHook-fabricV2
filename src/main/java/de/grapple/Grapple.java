package de.grapple;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public class Grapple implements ModInitializer {
    private static final int COOLDOWN = 20; // Ticks, 20 = 1 Sekunde
    private final Map<UUID, Long> safeUntil = new HashMap<>();

    @Override
    public void onInitialize() {
        UseItemCallback.EVENT.register((player, level, hand) -> {
            ItemStack stack = player.getItemInHand(hand);
            String type = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY)
                .copyTag().getStringOr("grapple", "");
            if (type.isEmpty()) return InteractionResult.PASS;
            if (level.isClientSide() || !(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
            if (sp.getCooldowns().isOnCooldown(stack)) return InteractionResult.SUCCESS;

            ServerLevel world = (ServerLevel) level;
            double range = type.equals("diamond") ? 40 : 20;
            HitResult hit = sp.pick(range, 1.0F, false);
            if (hit.getType() != HitResult.Type.BLOCK) return InteractionResult.SUCCESS;

            Vec3 start = sp.getEyePosition();
            Vec3 way = hit.getLocation().subtract(start);
            double dist = way.length();

            // Seil aus Partikeln
            for (double d = 1; d < dist; d += 0.5) {
                Vec3 p = start.add(way.normalize().scale(d));
                world.sendParticles(ParticleTypes.CRIT, p.x, p.y - 0.3, p.z, 1, 0, 0, 0, 0);
            }

            double speed = Math.min(4.0, 0.4 + dist * 0.09);
            sp.setDeltaMovement(way.normalize().scale(speed).add(0, 0.35, 0));
            sp.hurtMarked = true;
            sp.resetFallDistance();
            safeUntil.put(sp.getUUID(), world.getGameTime() + 200);

            world.playSound(null, sp.blockPosition(), SoundEvents.FISHING_BOBBER_THROW,
                SoundSource.PLAYERS, 1F, 0.6F);
            sp.getCooldowns().addCooldown(stack, COOLDOWN);
            stack.hurtAndBreak(1, sp, hand);
            return InteractionResult.SUCCESS;
        });

        // 10 Sekunden lang kein Fallschaden nach dem Ziehen
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) ->
            !(source.is(DamageTypeTags.IS_FALL)
                && safeUntil.getOrDefault(entity.getUUID(), 0L) > entity.level().getGameTime()));
    }
}
