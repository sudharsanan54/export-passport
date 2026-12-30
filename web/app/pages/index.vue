<script setup lang="ts">
const title = 'Export Passport: carbon and origin evidence for Indian exporters'
const description =
  'Collect supplier, shipment and carbon data once, then share one trusted pack with overseas buyers.'
useSeoMeta({ title, description, ogTitle: title, ogDescription: description, ogType: 'website' })

const marks = [
  { name: 'Goods code', value: '7318 15' },
  { name: 'Net weight', value: '18.4 t' },
  { name: 'Made at', value: 'Coimbatore 2' },
  { name: 'Own fuel', value: '0.21 t/t' },
  { name: 'Steel data', waiting: 'Waiting for the mill' },
  { name: 'Verified', waiting: 'Visit on 4 January' },
  { name: 'Origin paper', waiting: 'Not uploaded' },
]
</script>

<template>
  <main class="home">
    <div>
      <h1 class="stencil">See what your buyer still needs before the ship leaves</h1>
      <p class="lead">
        European buyers now ask for carbon and origin evidence. Export Passport helps small Indian
        exporters collect it once, trace every number to its source, and share one pack the buyer
        can check.
      </p>
      <p>
        We are building it now, starting with iron and steel goods for the EU. It will prepare and
        record data. It will not certify it.
      </p>
      <h2>Server</h2>
      <ServerStatus />
    </div>
    <section aria-labelledby="example">
      <h2 id="example">An invented example</h2>
      <ContainerDoor
        buyer="Halvorsen Bouw"
        port="Rotterdam"
        order="EP-118"
        cases="1-46"
        sails="Sails 7 January"
        :marks="marks"
      />
    </section>
  </main>
</template>
