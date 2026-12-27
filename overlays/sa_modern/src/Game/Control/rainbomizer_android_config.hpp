#pragma once

#include <algorithm>
#include <cctype>
#include <cstdlib>
#include <fstream>
#include <string>

// Rainbomizer Android configuration. The file is read once per process:
// edits take effect after the game is restarted.
namespace RainbomizerAndroid {
struct TrafficConfig {
    bool enabled, cars, bikes, boats, aircraft, trains, trailers, exotics;
    int carsPercent, bikesPercent, boatsPercent, aircraftPercent, trainsPercent, trailersPercent, exoticsPercent;
    int forcedVehicleId;
    TrafficConfig() : enabled(true), cars(true), bikes(true), boats(false), aircraft(false),
        trains(false), trailers(false), exotics(true), carsPercent(25), bikesPercent(10),
        boatsPercent(0), aircraftPercent(0), trainsPercent(0), trailersPercent(0),
        exoticsPercent(25), forcedVehicleId(-1) {}
};

struct Config {
    TrafficConfig traffic;
    bool randomPeds, randomCJModel, randomCutsceneActors, randomSpecialPeds, randomPedBehavior, randomPedWeapons, randomPedDrops, vehicleColors;
    bool missionVehicles, missionVehicleVisuals, missionsRandom, missionItems;
    bool textsAndAudio, mapIcons, hudColors, inventoryIcons;
    bool fireColors, explosionColors, coronaColors, timecycleColors, randomPickups;
    Config() : randomPeds(true), randomCJModel(false), randomCutsceneActors(false), randomSpecialPeds(false), randomPedBehavior(true), randomPedWeapons(true), randomPedDrops(true), vehicleColors(true),
        missionVehicles(false), missionVehicleVisuals(false), missionsRandom(true), missionItems(true),
        textsAndAudio(true), mapIcons(true), hudColors(true), inventoryIcons(true),
        fireColors(true), explosionColors(true), coronaColors(true), timecycleColors(true), randomPickups(true) {}
};

inline std::string Trim(const std::string& value) {
    const std::string::size_type first = value.find_first_not_of(" \t\r\n");
    if (first == std::string::npos) return std::string();
    const std::string::size_type last = value.find_last_not_of(" \t\r\n");
    return value.substr(first, last - first + 1);
}

inline void ToLower(std::string& value) {
    for (std::string::size_type i = 0; i < value.size(); ++i)
        value[i] = (char)std::tolower((unsigned char)value[i]);
}

inline bool ParseBool(const std::string& value, bool& result) {
    std::string v = value;
    ToLower(v);
    if (v == "true" || v == "1" || v == "yes" || v == "on") {
        result = true; return true;
    }
    if (v == "false" || v == "0" || v == "no" || v == "off") {
        result = false; return true;
    }
    return false;
}

inline void ApplyBool(const std::string& key, const std::string& value, bool& target) {
    bool parsed = target;
    if (ParseBool(value, parsed)) target = parsed;
}

inline void ApplyPercent(const std::string& value, int& target) {
    char* end = 0;
    const long parsed = std::strtol(value.c_str(), &end, 10);
    if (end != value.c_str() && end && *end == '\0' && parsed >= 0 && parsed <= 100)
        target = (int)parsed;
}

inline void LoadConfig(Config& cfg) {
    // GTASA_USER_DIR is <selected game data>/Usuario on Android. Resolve the
    // INI beside the game data, not relative to the process working directory.
    const char* userDir = std::getenv("GTASA_USER_DIR");
    std::string path = userDir ? std::string(userDir) + "/../rainbomizer.ini" : "rainbomizer.ini";
    std::ifstream file(path.c_str());
    if (!file.is_open()) return; // Missing config: retain safe defaults.
    std::string line, section;
    while (std::getline(file, line)) {
        line = Trim(line);
        if (line.empty() || line[0] == ';' || line[0] == '#') continue;
        if (line.front() == '[' && line.back() == ']') {
            section = line.substr(1, line.size() - 2);
            ToLower(section);
            continue;
        }
        const std::string::size_type equal = line.find('=');
        if (equal == std::string::npos) continue;
        std::string key = Trim(line.substr(0, equal));
        std::string value = Trim(line.substr(equal + 1));
        ToLower(key);
        if (section == "general") {
            if (key == "randomtraffic") ApplyBool(key, value, cfg.traffic.enabled);
            else if (key == "randompeds") ApplyBool(key, value, cfg.randomPeds);
            else if (key == "randomcjmodel") ApplyBool(key, value, cfg.randomCJModel);
            else if (key == "randomcutsceneactors") ApplyBool(key, value, cfg.randomCutsceneActors);
            else if (key == "randomspecialpeds") ApplyBool(key, value, cfg.randomSpecialPeds);
            else if (key == "randompedbehavior") ApplyBool(key, value, cfg.randomPedBehavior);
            else if (key == "randompedweapons") ApplyBool(key, value, cfg.randomPedWeapons);
            else if (key == "randompeddrops") ApplyBool(key, value, cfg.randomPedDrops);
        } else if (section == "vehicles") {
            if (key == "vehiclecolors") ApplyBool(key, value, cfg.vehicleColors);
            else if (key == "missionvehicles") ApplyBool(key, value, cfg.missionVehicles);
            else if (key == "missionvehiclevisuals") ApplyBool(key, value, cfg.missionVehicleVisuals);
        } else if (section == "missions") {
            if (key == "missionsrandom") ApplyBool(key, value, cfg.missionsRandom);
            else if (key == "missionitems") ApplyBool(key, value, cfg.missionItems);
        } else if (section == "interface") {
            if (key == "textsandaudio") ApplyBool(key, value, cfg.textsAndAudio);
            else if (key == "mapicons") ApplyBool(key, value, cfg.mapIcons);
            else if (key == "hudcolors") ApplyBool(key, value, cfg.hudColors);
            else if (key == "inventoryicons") ApplyBool(key, value, cfg.inventoryIcons);
        } else if (section == "effects") {
            if (key == "firecolors") ApplyBool(key, value, cfg.fireColors);
            else if (key == "explosioncolors") ApplyBool(key, value, cfg.explosionColors);
            else if (key == "coronacolors") ApplyBool(key, value, cfg.coronaColors);
        } else if (section == "world") {
            if (key == "timecyclecolors") ApplyBool(key, value, cfg.timecycleColors);
            else if (key == "randompickups") ApplyBool(key, value, cfg.randomPickups);
        } else if (section == "traffic") {
            if (key == "cars") ApplyBool(key, value, cfg.traffic.cars);
            else if (key == "bikes") ApplyBool(key, value, cfg.traffic.bikes);
            else if (key == "boats") ApplyBool(key, value, cfg.traffic.boats);
            else if (key == "aircraft") ApplyBool(key, value, cfg.traffic.aircraft);
            else if (key == "trains") ApplyBool(key, value, cfg.traffic.trains);
            else if (key == "trailers") ApplyBool(key, value, cfg.traffic.trailers);
            else if (key == "exotics") ApplyBool(key, value, cfg.traffic.exotics);
            else if (key == "carspercent") ApplyPercent(value, cfg.traffic.carsPercent);
            else if (key == "bikespercent") ApplyPercent(value, cfg.traffic.bikesPercent);
            else if (key == "boatspercent") ApplyPercent(value, cfg.traffic.boatsPercent);
            else if (key == "aircraftpercent") ApplyPercent(value, cfg.traffic.aircraftPercent);
            else if (key == "trainspercent") ApplyPercent(value, cfg.traffic.trainsPercent);
            else if (key == "trailerspercent") ApplyPercent(value, cfg.traffic.trailersPercent);
            else if (key == "exoticspercent") ApplyPercent(value, cfg.traffic.exoticsPercent);
        }
    }
    // These two experiments have caused visible player/cutscene corruption.
    // Keep them forcibly disabled until compatible model pools are implemented,
    // even if an older rainbomizer.ini still contains true.
    cfg.randomCJModel = false;
    cfg.randomCutsceneActors = false;
    // Same-class replacements can still break model-specific mission roles (tow, ambulance, fire, police).
    // Keep the experimental mission vehicle hooks dormant until role-aware pools are implemented.
    cfg.missionVehicles = false;
    cfg.missionVehicleVisuals = false;
}

inline Config CreateConfig() {
    Config value;
    LoadConfig(value);
    return value;
}

inline const Config& GetConfig() {
    static const Config config = CreateConfig();
    return config;
}

inline const TrafficConfig& GetTrafficConfig() {
    return GetConfig().traffic;
}
} // namespace RainbomizerAndroid
