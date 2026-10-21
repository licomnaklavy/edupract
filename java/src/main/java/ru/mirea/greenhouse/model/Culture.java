package ru.mirea.greenhouse.model;

/** Культура тепличного комплекса. */
public class Culture {
    private final int id;
    private final String name;
    private final double optimalTemp;
    private final double optimalHumidity;
    private final int growthDays;

    public Culture(int id, String name, double optimalTemp,
                   double optimalHumidity, int growthDays) {
        this.id = id;
        this.name = name;
        this.optimalTemp = optimalTemp;
        this.optimalHumidity = optimalHumidity;
        this.growthDays = growthDays;
    }

    public int getId() { return id; }
    public String getName() { return name; }
    public double getOptimalTemp() { return optimalTemp; }
    public double getOptimalHumidity() { return optimalHumidity; }
    public int getGrowthDays() { return growthDays; }

    @Override
    public String toString() {
        return String.format("Culture{id=%d, name='%s', T=%.1f, H=%.1f, days=%d}",
                id, name, optimalTemp, optimalHumidity, growthDays);
    }
}