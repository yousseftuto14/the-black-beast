// Modèle de schéma Room — NON COMPILÉ (hors source set Gradle).
// Source de vérité unique pour messages, membres, tournois, meta et decks.
package com.youssef.clashintel.data

/*
@Database(
    entities = [Member::class, Message::class, Tournament::class, MetaEntry::class, Deck::class],
    version = 1,
    exportSchema = true
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun communityDao(): CommunityDao

    companion object {
        fun build(context: Context): AppDatabase = Room.databaseBuilder(
            context.applicationContext,
            AppDatabase::class.java,
            "blackbeast.db"
        ).fallbackToDestructiveMigration().build()
    }
}
*/
