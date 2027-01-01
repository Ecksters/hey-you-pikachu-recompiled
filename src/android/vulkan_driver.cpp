// Keep the system Vulkan loader unless an Adreno device lacks RT64's extensions.
#define VK_NO_PROTOTYPES
#include <vulkan/vulkan.h>
#include <adrenotools/driver.h>
#include <android/api-level.h>
#include <dlfcn.h>
#include <jni.h>
#include <SDL_vulkan.h>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

namespace {
    std::string libraries, cache;
    enum class Support { Unknown, Missing, Ready };

    // Probe each loader through its own dispatch table, before Volk creates the game instance.
    Support probe(PFN_vkGetInstanceProcAddr get, const char* label) {
        if (!get) return Support::Unknown;
        auto create = reinterpret_cast<PFN_vkCreateInstance>(get(nullptr, "vkCreateInstance"));
        if (!create) return Support::Unknown;
        VkApplicationInfo app{VK_STRUCTURE_TYPE_APPLICATION_INFO};
        app.pApplicationName = "RT64";
        app.apiVersion = VK_API_VERSION_1_1;
        VkInstanceCreateInfo info{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};
        info.pApplicationInfo = &app;
        VkInstance instance{};
        if (create(&info, nullptr, &instance) != VK_SUCCESS) return Support::Unknown;

        auto devices = reinterpret_cast<PFN_vkEnumeratePhysicalDevices>(get(instance, "vkEnumeratePhysicalDevices"));
        auto properties = reinterpret_cast<PFN_vkGetPhysicalDeviceProperties>(get(instance, "vkGetPhysicalDeviceProperties"));
        auto extensions = reinterpret_cast<PFN_vkEnumerateDeviceExtensionProperties>(get(instance, "vkEnumerateDeviceExtensionProperties"));
        auto destroy = reinterpret_cast<PFN_vkDestroyInstance>(get(instance, "vkDestroyInstance"));
        Support support = Support::Unknown;
        uint32_t count = 1;
        VkPhysicalDevice gpu{};
        if (devices(instance, &count, &gpu) == VK_SUCCESS && count == 1) {
            VkPhysicalDeviceProperties props{};
            properties(gpu, &props);
            // Restrict fallback to Qualcomm Adreno. Leave other vendors on SDL's loader.
            if (props.vendorID == 0x5143 && std::strstr(props.deviceName, "Adreno") &&
                extensions(gpu, nullptr, &count, nullptr) == VK_SUCCESS) {
                std::vector<VkExtensionProperties> list(count);
                if (extensions(gpu, nullptr, &count, list.data()) == VK_SUCCESS) {
                    bool indexing = false, scalar = false, swapchain = false;
                    for (const auto& e : list) {
                        indexing |= !strcmp(e.extensionName, VK_EXT_DESCRIPTOR_INDEXING_EXTENSION_NAME);
                        scalar |= !strcmp(e.extensionName, VK_EXT_SCALAR_BLOCK_LAYOUT_EXTENSION_NAME);
                        swapchain |= !strcmp(e.extensionName, VK_KHR_SWAPCHAIN_EXTENSION_NAME);
                    }
                    if (indexing && scalar) {
                        auto query = reinterpret_cast<PFN_vkGetPhysicalDeviceFeatures2>(
                            get(instance, "vkGetPhysicalDeviceFeatures2"));
                        if (!query) {
                            destroy(instance, nullptr);
                            return Support::Unknown;
                        }
                        VkPhysicalDeviceDescriptorIndexingFeatures idx{
                            VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DESCRIPTOR_INDEXING_FEATURES};
                        VkPhysicalDeviceScalarBlockLayoutFeatures layout{
                            VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SCALAR_BLOCK_LAYOUT_FEATURES};
                        VkPhysicalDeviceFeatures2 features{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2};
                        features.pNext = &idx;
                        idx.pNext = &layout;
                        query(gpu, &features);
                        indexing = idx.descriptorBindingPartiallyBound && idx.descriptorBindingVariableDescriptorCount &&
                                   idx.runtimeDescriptorArray && idx.shaderSampledImageArrayNonUniformIndexing;
                        scalar = layout.scalarBlockLayout;
                    }
                    support = indexing && scalar && swapchain ? Support::Ready : Support::Missing;
                    std::fprintf(stderr, "[vulkan] %s %s indexing=%d scalar=%d swapchain=%d\n",
                                 label, props.deviceName, indexing, scalar, swapchain);
                }
            }
        }
        destroy(instance, nullptr);
        return support;
    }

    PFN_vkGetInstanceProcAddr chooseLoader() {
        if (libraries.empty() || cache.empty() || android_get_device_api_level() < 28) return nullptr;
        auto system = reinterpret_cast<PFN_vkGetInstanceProcAddr>(SDL_Vulkan_GetVkGetInstanceProcAddr());
        if (probe(system, "system") != Support::Missing) return nullptr;
        // Both the loader helpers and the pinned driver live in the signed APK's native directory.
        void* handle = adrenotools_open_libvulkan(RTLD_NOW, ADRENOTOOLS_DRIVER_CUSTOM,
            android_get_device_api_level() < 29 ? cache.c_str() : nullptr, libraries.c_str(),
            libraries.c_str(), "libturnip.so", nullptr, nullptr);
        if (handle) {
            auto custom = reinterpret_cast<PFN_vkGetInstanceProcAddr>(dlsym(handle, "vkGetInstanceProcAddr"));
            if (probe(custom, "bundled") == Support::Ready) {
                std::fprintf(stderr, "[vulkan] Using app-local Turnip\n");
                return custom;
            }
        }
        std::fprintf(stderr, "[vulkan] Turnip unavailable, keeping system Vulkan\n");
        return nullptr;
    }
}

extern "C" JNIEXPORT void JNICALL Java_com_hyprecomp_pikachu_HypNative_configureVulkan(
    JNIEnv* env, jclass, jstring libDir, jstring cacheDir) {
    auto directory = [env](jstring dir) {
        const char* chars = env->GetStringUTFChars(dir, nullptr);
        if (!chars) return std::string{};
        std::string value(chars);
        env->ReleaseStringUTFChars(dir, chars);
        return value + "/";
    };
    libraries = directory(libDir);
    cache = directory(cacheDir);
}

extern "C" PFN_vkGetInstanceProcAddr hypAndroidVulkanLoader() {
    static const auto selected = chooseLoader();
    return selected;
}
