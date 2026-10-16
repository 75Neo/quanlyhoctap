<script setup lang="ts">
definePage({ meta: { layout: "auth" } });
</script>

<template>
    <div class="min-h-screen bg-gradient-to-br from-blue-50 via-slate-50 to-blue-100 flex flex-col justify-center items-center p-4 sm:p-6 lg:p-8 selection:bg-blue-600 selection:text-white">
        <div class="w-full max-w-md">
            <div class="bg-white/95 backdrop-blur-md rounded-2xl shadow-xl shadow-blue-900/10 border border-blue-100 p-6 sm:p-8 transition-all duration-300">
                <!-- Header Branding -->
                <div class="text-center mb-8">
                    <div
                        class="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-tr from-blue-700 to-blue-500 text-white shadow-lg shadow-blue-500/30 mb-4 ring-4 ring-blue-50">
                        <GraduationCap class="w-8 h-8" />
                    </div>
                    <h1 class="text-2xl font-extrabold tracking-tight text-slate-800">
                        Hệ thống quản lý học tập 
                    </h1>
                    <p class="text-xs font-semibold text-blue-600 tracking-wider mt-1">
                        Cổng thông tin Đào Tạo & Quản Lý
                    </p>
                    <div class="h-1 w-12 bg-blue-600 rounded-full mx-auto mt-3"></div>
                </div>
            </div>
        </div>
    </div>

</template>