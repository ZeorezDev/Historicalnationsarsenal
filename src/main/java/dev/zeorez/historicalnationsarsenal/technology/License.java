package dev.zeorez.historicalnationsarsenal.technology;

import java.util.UUID;

public record License(UUID id, UUID seller, UUID buyer, String item, int price, String currency,
                      int days, boolean revocable, State state, long start) {
    public enum State { OFFER, SETTLING, ACTIVE, CLOSED }

    public License {
        if (seller.equals(buyer) || item.isBlank() || price < 0 || currency.isBlank() || days < 0 || days > 36500)
            throw new IllegalArgumentException("Invalid license terms");
    }

    public boolean live(long today) {
        return state == State.ACTIVE && today >= start && (days == 0 || today - start < days);
    }

    public boolean canClose(UUID nation) {
        return state == State.OFFER && (seller.equals(nation) || buyer.equals(nation))
                || state == State.ACTIVE && revocable && seller.equals(nation);
    }

    public License change(State next, long day) {
        if (!(state == State.OFFER && (next == State.SETTLING || next == State.CLOSED)
                || state == State.SETTLING && (next == State.ACTIVE || next == State.OFFER)
                || state == State.ACTIVE && revocable && next == State.CLOSED))
            throw new IllegalStateException("Invalid license transition");
        return new License(id, seller, buyer, item, price, currency, days, revocable, next,
                next == State.SETTLING ? day : next == State.ACTIVE ? start : 0);
    }
}
